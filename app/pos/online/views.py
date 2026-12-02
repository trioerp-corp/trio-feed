"""Pages of the online store and the shipping companies (1.27). Only for a clothes / shoes business with the parts on
(core.modules ModuleGuard: /ui/online/ = «online_store», /ui/shipping/ = «shipping»)."""
import datetime as dt
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from core import currency as CUR
from core.models import CompanySettings
from inventory.models import Item
from treasury.models import CashBox

from . import catalog, crypto, sync
from . import orders as O
from .carriers import CARRIERS, carrier_api
from .models import CARRIERS as CARRIER_CHOICES
from .models import PLATFORMS, STATUSES, Carrier, ItemFlag, Listing, OnlineOrder, OnlineOrderLine, Settlement, Store, SyncLog
from .net import ApiError
from .platforms import CONNECTORS, connector

STEPS = [("new", "🆕"), ("preparing", "📦"), ("shipped", "🚚"), ("delivered", "✅"), ("returned", "↩"), ("cancelled", "✖")]
HELP = {
    "shopify": ["من لوحة Shopify: الإعدادات ← التطبيقات والقنوات ← تطوير التطبيقات ← أنشئ تطبيقًا (مثال: Trio).",
                "في «إعدادات Admin API» فعّل الصلاحيات: read_products, write_products, read_inventory, write_inventory, read_orders, write_orders, read_locations, write_merchant_managed_fulfillment_orders.",
                "ثبّت التطبيق وانسخ «مفتاح Admin API» (يظهر مرة واحدة) والصقه هنا مع عنوان متجرك."],
    "woo": ["من لوحة ووردبريس: WooCommerce ← الإعدادات ← متقدم ← REST API ← أضف مفتاحًا.",
            "اختر مستخدمًا مديرًا وصلاحية «قراءة/كتابة» ثم انسخ المفتاحين (Consumer key / Consumer secret) والصقهما هنا مع عنوان موقعك."],
    "easyorders": ["من لوحة EasyOrders: الإعدادات ← Public API ← أنشئ مفتاحًا بالصلاحيات: products:read, products:update, orders:read, orders:update.",
                   "واجهة EasyOrders لا تتيح قائمة الطلبات، فيقرأ البرنامج الطلبات برقمها واحدًا بعد الآخر: اكتب آخر رقم طلب لديك الآن ليبدأ بما بعده.",
                   "لكل مقاس ولون على EasyOrders كود (taager code) يُكتب كالباركود في البرنامج ليتحدث رصيده."],
}
CARRIER_HELP = {
    "bosta": "من لوحة بوسطة: الإعدادات ← API Integration ← أنشئ مفتاحًا بصلاحية «قراءة/كتابة».",
    "mylerz": "اطلب من مايلرز حساب ربط (Integration) — يرسلون اسم المستخدم وكلمة السر.",
    "aramex": "اطلب من أرامكس بيانات حساب الربط: UserName, Password, AccountNumber, AccountPin, AccountEntity.",
    "own": "مندوب التوصيل الخاص بالمنشأة: بدون ربط، وتنقل الطلب بنفسك (تم الشحن ← تم التسليم) ويسلّم المبلغ في الخزينة.",
}


def _owner(user):
    from pos.voids import is_owner

    return user.is_superuser or is_owner(user)


def _guard(request, part="online_store"):
    from ui.shop import can_see_cash

    if not can_see_cash(request.user):
        raise PermissionDenied("هذه الصفحة للمالك والمدير")
    s = CompanySettings.get()
    if not sync.gate(s):
        messages.info(request, "المتجر الإلكتروني متاح لأنشطة الملابس والأحذية والشنط")
        return None
    return s


def _errs(request, e):
    for m in getattr(e, "messages", None) or [getattr(e, "message", str(e))]:
        messages.error(request, m)


def _dec(v, default=None):
    try:
        d = Decimal(str(v).replace(",", "").replace("٫", ".").strip())
        return d if d.is_finite() else default
    except (InvalidOperation, ValueError):
        return default


def _date(v, default):
    try:
        return dt.date.fromisoformat(str(v))
    except (TypeError, ValueError):
        return default


def _item_by_code(text):
    t = str(text or "").strip()
    if not t:
        return None
    it = catalog.find_item(t, t) or Item.objects.filter(code=t).first()
    if not it:
        raise ValidationError(f"لا يوجد صنف بالكود أو الباركود «{t}»")
    return it


# ------------------------------------------------------------------------------------------------ orders board
@login_required
def board(request):
    s = _guard(request)
    if s is None:
        return redirect("home")
    if request.method == "POST":
        op = request.POST.get("op")
        if op == "sync":
            sync.kick()
            messages.success(request, "بدأت المزامنة الآن في الخلفية — حدّث الصفحة بعد دقيقة")
        return redirect(request.get_full_path())
    st = request.GET.get("s", "")
    q = request.GET.get("q", "").strip()
    qs = OnlineOrder.objects.select_related("store", "carrier").prefetch_related("lines")
    if q:
        from django.db.models import Q

        qs = qs.filter(Q(number__icontains=q) | Q(customer__icontains=q) | Q(phone__icontains=q) | Q(awb=q))
    cols = []
    for key, icon in STEPS[:4]:
        rows = qs.filter(status=key)
        if key == "delivered":
            rows = rows.filter(closed_at__gte=timezone.now() - dt.timedelta(days=7))
        cols.append(dict(key=key, icon=icon, name=dict(STATUSES)[key], rows=list(rows[:60])))
    closed = list(qs.filter(status__in=(st,) if st in ("returned", "cancelled", "delivered") else ("returned", "cancelled"))[:40])
    stores = list(Store.objects.all())
    return render(request, "online/board.html", dict(
        cols=cols, closed=closed, q=q, st=st, stores=stores, counts=O.counts(), owner=_owner(request.user),
        carriers=Carrier.objects.filter(active=True), problems=SyncLog.objects.filter(level="error", at__gte=timezone.now() - dt.timedelta(days=1)).count(),
        no_store=not stores and not Carrier.objects.exists()))


def _ship(request, order, carrier):
    """Creates the shipment at the company (its tracking number), then moves the order (stock out, sale posted)."""
    awb, ref = request.POST.get("awb", "").strip(), ""
    if carrier.kind != "own":
        res = carrier_api(carrier).create(order)
        awb, ref = res["awb"], res.get("ref", "")
        O.log("ok", "ship", f"أنشأت {carrier.name} الشحنة {awb} للطلب {order.number}", carrier=carrier, order=order)
    try:
        return O.ship(order, carrier, awb=awb, ref=ref, user=request.user)
    except ValidationError:
        if awb and carrier.kind != "own":
            O.log("error", "ship", f"أُنشئت الشحنة {awb} عند {carrier.name} لكن لم يُسجَّل الشحن في البرنامج — ألغها من لوحة الشركة أو أعد المحاولة",
                  carrier=carrier, order=order)
        raise


@login_required
def order_page(request, pk):
    s = _guard(request)
    if s is None:
        return redirect("home")
    order = get_object_or_404(OnlineOrder.objects.select_related("store", "carrier", "payer"), pk=pk)
    if request.method == "POST":
        op = request.POST.get("op")
        try:
            if op == "prepare":
                O.prepare(order, request.user)
                messages.success(request, "الطلب قيد التجهيز ✔")
            elif op == "new":
                O.back_to_new(order, request.user)
            elif op == "ship":
                c = get_object_or_404(Carrier, pk=request.POST.get("carrier") or 0, active=True)
                for f in ("customer", "phone", "city", "district", "address"):
                    if request.POST.get(f) is not None:
                        setattr(order, f, request.POST.get(f, "").strip()[:OnlineOrder._meta.get_field(f).max_length])
                order.save()
                o = _ship(request, order, c)
                messages.success(request, f"تم الشحن ✔ {c.name}" + (f" — رقم البوليصة {o.awb}" if o.awb else "") + " — خُصمت القطع من المخزن وسُجّل البيع")
            elif op == "deliver":
                O.deliver(order, request.user)
                messages.success(request, "تم التسليم ✔")
            elif op == "cancel":
                O.cancel(order, request.POST.get("reason", ""), request.user)
                messages.success(request, "أُلغي الطلب وحُرّرت قطعه المحجوزة")
            elif op == "return":
                box = CashBox.objects.filter(pk=request.POST.get("box") or 0, active=True).first() if request.POST.get("refund") == "1" else None
                O.return_order(order, request.user, refund_box=box, reason=request.POST.get("reason", ""))
                messages.success(request, "سُجّل المرتجع: رجعت القطع للمخزن وعُكس قيد البيع")
            elif op == "line":
                ln = get_object_or_404(OnlineOrderLine, pk=request.POST.get("line") or 0, order=order)
                O.set_line_item(ln, _item_by_code(request.POST.get("code")))
                messages.success(request, "رُبط البند بالصنف ✔ — وتُربط طلباته القادمة تلقائيًا")
            elif op == "track" and order.carrier_id:
                n = sync.track_carrier(order.carrier, limit=1) if order.status == "shipped" else 0
                messages.info(request, "تغيرت حالة الطلب حسب شركة الشحن" if n else "لا جديد من شركة الشحن")
        except (ValidationError, ApiError) as e:
            _errs(request, e)
        return redirect("online_order", pk=order.pk)
    return render(request, "online/order.html", dict(
        o=order, lines=order.lines.select_related("item"), carriers=Carrier.objects.filter(active=True),
        boxes=CashBox.objects.filter(active=True).order_by("order", "id"), logs=order.logs.all()[:30], owner=_owner(request.user),
        can_label=bool(order.awb and order.carrier_id and order.carrier.kind != "own"), steps=STEPS[:4],
        step_i=[k for k, _ in STEPS].index(order.status)))


@login_required
def order_print(request, pk, kind):
    if _guard(request) is None:
        return redirect("home")
    order = get_object_or_404(OnlineOrder, pk=pk)
    from pos.receipt import ctx

    title = "فاتورة طلب أونلاين" if kind == "invoice" else "إذن تجهيز طلب"
    c = ctx(order.branch)
    c.update(o=order, lines=order.lines.select_related("item"), invoice=kind == "invoice", rc_title=title)
    return render(request, "online/print.html", c)


@login_required
def order_label(request, pk):
    if _guard(request) is None:
        return redirect("home")
    order = get_object_or_404(OnlineOrder, pk=pk)
    if not (order.carrier_id and order.awb):
        raise Http404("لا توجد بوليصة لهذا الطلب")
    try:
        data = carrier_api(order.carrier).label(order)
    except ApiError as e:
        messages.error(request, f"لم تُطبع البوليصة: {e.message}")
        return redirect("online_order", pk=order.pk)
    r = HttpResponse(data, content_type="application/pdf")
    r["Content-Disposition"] = f'inline; filename="awb-{order.awb}.pdf"'
    return r


@login_required
def manual_order(request):
    s = _guard(request)
    if s is None:
        return redirect("home")
    if request.method == "POST":
        lines = []
        for code, q, p in zip(request.POST.getlist("code"), request.POST.getlist("qty"), request.POST.getlist("price")):
            if not code.strip():
                continue
            try:
                it = _item_by_code(code)
            except ValidationError as e:
                _errs(request, e)
                return render(request, "online/new.html", dict(post=request.POST, rows=range(6)))
            lines.append(dict(item=it.pk, qty=_dec(q, Decimal(1)) or Decimal(1), price=_dec(p)))
        try:
            o = O.manual(dict(request.POST.items(), lines=lines), request.user)
            messages.success(request, f"سُجّل الطلب {o.number} ✔ وحُجزت قطعه")
            return redirect("online_order", pk=o.pk)
        except ValidationError as e:
            _errs(request, e)
        return render(request, "online/new.html", dict(post=request.POST, rows=range(6)))
    return render(request, "online/new.html", dict(post={}, rows=range(6)))


# ------------------------------------------------------------------------------------------------ stores (connect / test / disconnect)
def _creds_from(request, cls, old):
    out = dict(old)
    for key, _, secret in cls.fields:
        v = request.POST.get(key, "").strip()
        if v or not secret:
            out[key] = v
    return out


@login_required
def stores(request):
    s = _guard(request)
    if s is None:
        return redirect("home")
    owner = _owner(request.user)
    if request.method == "POST":
        if not owner:
            raise PermissionDenied("ربط المتاجر للمالك")
        op = request.POST.get("op")
        try:
            if op == "add":
                plat = request.POST.get("platform")
                if plat not in CONNECTORS:
                    raise ValidationError("اختر المنصة")
                st = Store(platform=plat, name=request.POST.get("name", "").strip()[:100] or dict(PLATFORMS)[plat],
                           address=request.POST.get("address", "").strip()[:300], api_url=request.POST.get("api_url", "").strip()[:300],
                           branch=catalog.main_branch())
                creds = _creds_from(request, CONNECTORS[plat], {})
                if plat == "easyorders":
                    creds["start"] = int(_dec(request.POST.get("start"), Decimal(0)) or 0)
                if not all(creds.get(k) for k, _, _ in CONNECTORS[plat].fields):
                    raise ValidationError("اكتب بيانات الدخول كاملة")
                st.secret = crypto.seal(creds)
                name = connector(st).test()  # nothing is saved before the platform says yes
                st.status, st.status_msg, st.last_ok = "ok", f"متصل: {name}", timezone.now()
                st.cursor = connector(st).first_cursor()
                st.save()
                r = catalog.refresh(st)
                O.log("ok", "connect", f"رُبط {st.name} ({name}) — {r['read']} منتج / مقاس، رُبط منها تلقائيًا {r['linked']}", store=st)
                messages.success(request, f"تم الربط ✔ {name} — قُرئ {r['read']} منتج / مقاس ورُبط {r['linked']} تلقائيًا بالـ SKU")
                return redirect("online_store", pk=st.pk)
            st = get_object_or_404(Store, pk=request.POST.get("pk") or 0)
            if op == "test":
                name = connector(st).test()
                st.status, st.status_msg, st.last_ok = "ok", f"متصل: {name}", timezone.now()
                st.save(update_fields=["status", "status_msg", "last_ok", "location"])
                messages.success(request, f"الاتصال سليم ✔ {name}")
            elif op == "keys":
                cls = CONNECTORS[st.platform]
                creds = _creds_from(request, cls, crypto.unseal(st.secret) if st.secret else {})
                tmp = Store(platform=st.platform, address=request.POST.get("address", st.address).strip(), api_url=request.POST.get("api_url", st.api_url).strip(),
                            secret=crypto.seal(creds), location=st.location)
                connector(tmp).test()
                st.secret, st.address, st.api_url, st.active, st.status, st.status_msg = tmp.secret, tmp.address, tmp.api_url, True, "ok", "تم تحديث بيانات الدخول"
                st.save()
                messages.success(request, "حُفظت بيانات الدخول الجديدة ✔")
            elif op == "cfg":
                from pos.models import Branch

                st.name = request.POST.get("name", st.name).strip()[:100] or st.name
                st.push_stock, st.push_price, st.pull_orders = (request.POST.get(k) == "1" for k in ("push_stock", "push_price", "pull_orders"))
                st.buffer = int(_dec(request.POST.get("buffer"), Decimal(0)) or 0)
                b = Branch.objects.filter(pk=request.POST.get("branch") or 0, active=True).first()
                st.branch = b or st.branch
                st.active = request.POST.get("active") == "1" and bool(st.secret)
                st.save()
                messages.success(request, "تم الحفظ ✔")
            elif op == "disconnect":
                sync.disconnect(st)
                messages.success(request, f"فُصل {st.name} وحُذفت بيانات الدخول من الجهاز — طلباته وسجله باقية")
            elif op == "sync":
                msg = sync.run_store(st, force=True)
                messages.info(request, f"{st.name}: {msg}")
        except (ValidationError, ApiError) as e:
            _errs(request, e)
        except Exception as e:  # noqa: BLE001 — an answer the platform should not have sent: a message, never a 500 page
            import logging

            logging.getLogger(__name__).exception("online store op")
            messages.error(request, f"تعذّر إتمام العملية مع المنصة ({type(e).__name__}) — راجع البيانات وحاول مرة أخرى")
        return redirect("online_stores")
    from pos.models import Branch

    return render(request, "online/stores.html", dict(
        stores=Store.objects.select_related("branch"), platforms=PLATFORMS, owner=owner, help=HELP,
        fields={k: c.fields for k, c in CONNECTORS.items()}, branches=Branch.objects.filter(active=True),
        masks={st.pk: _masks(st) for st in Store.objects.all()}))


def _masks(st):
    try:
        c = crypto.unseal(st.secret) if st.secret else {}
    except ValidationError as e:
        return {"_": e.messages[0]}
    return {k: crypto.mask(v) for k, v in c.items() if k != "start"}


@login_required
def store_page(request, pk):
    s = _guard(request)
    if s is None:
        return redirect("home")
    st = get_object_or_404(Store, pk=pk)
    if request.method == "POST":
        op = request.POST.get("op")
        try:
            if op == "refresh":
                r = catalog.refresh(st)
                messages.success(request, f"قُرئ {r['read']} منتج / مقاس (جديد {r['new']}، حُذف من المنصة {r['gone']}) — رُبط تلقائيًا {r['linked']}")
            elif op == "auto":
                n = catalog.auto_map(st)
                messages.success(request, f"رُبط {n} تلقائيًا بالـ SKU / الباركود")
            elif op == "link":
                lst = get_object_or_404(Listing, pk=request.POST.get("lst") or 0, store=st)
                catalog.link(lst, _item_by_code(request.POST.get("code")))
                messages.success(request, "تم الربط ✔")
            elif op == "unlink":
                catalog.link(get_object_or_404(Listing, pk=request.POST.get("lst") or 0, store=st), None)
            elif op == "import":
                if not _owner(request.user):
                    raise PermissionDenied
                n = catalog.import_products(st, request.user)
                messages.success(request, f"أُضيف {n} صنف / مقاس إلى البرنامج من {st.name} ورُبطت — اكتب أرصدتها من الجرد أو المشتريات")
        except (ValidationError, ApiError) as e:
            _errs(request, e)
        return redirect(request.get_full_path())
    show = request.GET.get("show", "free")
    rows = Listing.objects.filter(store=st).select_related("item")
    if show == "free":
        rows = rows.filter(item__isnull=True)
    return render(request, "online/store.html", dict(st=st, rows=rows[:500], show=show, n_all=Listing.objects.filter(store=st).count(),
                                                     n_free=Listing.objects.filter(store=st, item__isnull=True).count(), owner=_owner(request.user)))


# ------------------------------------------------------------------------------------------------ items: where each shows
@login_required
def items(request):
    s = _guard(request)
    if s is None:
        return redirect("home")
    if request.method == "POST":
        ids = [int(x) for x in request.POST.getlist("pick") if x.isdigit()]
        picked = list(Item.objects.filter(pk__in=ids))
        a = request.POST.get("act", "")
        try:
            if not picked:
                raise ValidationError("اختر صنفًا واحدًا على الأقل")
            if a == "online_on":
                n = catalog.set_flags(picked, online=True)
            elif a == "online_off":
                n = catalog.set_flags(picked, online=False, at_pos=True)
            elif a == "pos_on":
                n = catalog.set_flags(picked, at_pos=True)
            elif a == "pos_off":
                n = catalog.set_flags(picked, at_pos=False, online=True)
            elif a == "price":
                p = request.POST.get("price", "").strip()
                val = None if p == "" else _dec(p)
                if p and (val is None or val <= 0):
                    raise ValidationError("اكتب سعر الأونلاين بالأرقام")
                n = catalog.set_flags(picked, price=val)
            elif a == "buffer":
                b = request.POST.get("buffer", "").strip()
                n = catalog.set_flags(picked, buffer=None if b == "" else int(_dec(b, Decimal(0)) or 0))
            else:
                raise ValidationError("اختر الإجراء")
            messages.success(request, f"تم ✔ ({n} صنف / مقاس) — تصل المتاجر في المزامنة القادمة")
        except ValidationError as e:
            _errs(request, e)
        return redirect(request.get_full_path())
    f = dict(cat=request.GET.get("cat", ""), size=request.GET.get("size", ""), color=request.GET.get("color", ""), q=request.GET.get("q", ""),
             where=request.GET.get("where", ""))
    rows = catalog.bulk_rows(cat=int(f["cat"]) if f["cat"].isdigit() else None, size=f["size"], color=f["color"], q=f["q"], where=f["where"])
    return render(request, "online/items.html", dict(rows=rows, f=f, opts=catalog.filters(),
                                                     n_online=ItemFlag.objects.filter(online=True).count(),
                                                     n_only=ItemFlag.objects.filter(online=True, at_pos=False).count()))


# ------------------------------------------------------------------------------------------------ log, report
@login_required
def log_page(request):
    if _guard(request) is None:
        return redirect("home")
    qs = SyncLog.objects.select_related("store", "carrier", "order")
    lv = request.GET.get("level", "")
    if lv in ("ok", "warn", "error"):
        qs = qs.filter(level=lv)
    return render(request, "online/log.html", dict(rows=qs[:300], level=lv, stores=Store.objects.all(), carriers=Carrier.objects.all()))


@login_required
def report(request):
    if _guard(request) is None:
        return redirect("home")
    today = timezone.localdate()
    start, end = _date(request.GET.get("from"), today.replace(day=1)), _date(request.GET.get("to"), today)
    rows = O.channels(start, end)
    return render(request, "online/report.html", dict(rows=rows, start=start, end=end))


# ------------------------------------------------------------------------------------------------ shipping companies
@login_required
def carriers_page(request):
    s = _guard(request, "shipping")
    if s is None:
        return redirect("home")
    owner = _owner(request.user)
    if request.method == "POST":
        if not owner:
            raise PermissionDenied("ربط شركات الشحن للمالك")
        op = request.POST.get("op")
        try:
            if op == "add":
                kind = request.POST.get("kind")
                if kind not in CARRIERS:
                    raise ValidationError("اختر شركة الشحن")
                cls = CARRIERS[kind]
                c = Carrier(kind=kind, name=request.POST.get("name", "").strip()[:100] or dict(CARRIER_CHOICES)[kind], api_url=request.POST.get("api_url", "").strip()[:300],
                            sender={k: request.POST.get("s_" + k, "").strip()[:200] for k, _ in cls.sender_fields})
                creds = _creds_from(request, cls, {})
                if cls.fields and not all(creds.get(k) for k, _, _ in cls.fields if k != "warehouse"):
                    raise ValidationError("اكتب بيانات الدخول كاملة")
                c.secret = crypto.seal(creds) if creds else ""
                name = carrier_api(c).test()
                c.status, c.status_msg, c.last_ok = "ok", name, timezone.now()
                c.save()
                O.carrier_partner(c)
                O.log("ok", "connect", f"رُبطت {c.name}: {name}", carrier=c)
                messages.success(request, f"تم الربط ✔ {name}")
            else:
                c = get_object_or_404(Carrier, pk=request.POST.get("pk") or 0)
                if op == "test":
                    messages.success(request, f"الاتصال سليم ✔ {carrier_api(c).test()}")
                elif op == "disconnect":
                    c.active, c.secret = False, ""
                    c.save(update_fields=["active", "secret"])
                    O.log("warn", "connect", f"فُصلت {c.name} وحُذفت بيانات الدخول", carrier=c)
                    messages.success(request, f"فُصلت {c.name} — شحناتها وحسابها باقية")
                elif op == "keys":
                    cls = CARRIERS[c.kind]
                    creds = _creds_from(request, cls, crypto.unseal(c.secret) if c.secret else {})
                    tmp = Carrier(kind=c.kind, api_url=request.POST.get("api_url", c.api_url).strip(), secret=crypto.seal(creds), sender=c.sender)
                    carrier_api(tmp).test()
                    c.secret, c.api_url, c.active = tmp.secret, tmp.api_url, True
                    c.sender = {k: request.POST.get("s_" + k, c.sender.get(k, "")).strip()[:200] for k, _ in cls.sender_fields}
                    c.save()
                    messages.success(request, "حُفظت البيانات ✔")
                elif op == "track":
                    n = sync.track_carrier(c)
                    messages.info(request, f"{c.name}: تغيرت حالة {n} طلب")
        except (ValidationError, ApiError) as e:
            _errs(request, e)
        return redirect("shipping")
    return render(request, "online/carriers.html", dict(
        carriers=Carrier.objects.all(), kinds=CARRIER_CHOICES, owner=owner, help=CARRIER_HELP,
        fields={k: c.fields for k, c in CARRIERS.items()}, sender_fields={k: c.sender_fields for k, c in CARRIERS.items()},
        on_road={c.pk: c.orders.filter(status="shipped").count() for c in Carrier.objects.all()}))


@login_required
def settle_page(request):
    s = _guard(request, "shipping")
    if s is None:
        return redirect("home")
    owner = _owner(request.user)
    rows = O.owed_rows()
    if request.method == "POST":
        op = request.POST.get("op")
        try:
            if op == "settle":
                row = next((r for r in rows if str(r["partner"].pk) == request.POST.get("partner")), None)
                if not row:
                    raise ValidationError("اختر الجهة")
                box = get_object_or_404(CashBox, pk=request.POST.get("box") or 0, active=True)
                st = O.settle(row["partner"], request.POST.get("amount"), box, fees=request.POST.get("fees") or 0,
                              date=_date(request.POST.get("date"), timezone.localdate()), note=request.POST.get("note", ""), user=request.user,
                              carrier=row["obj"] if row["kind"] == "carrier" else None, store=row["obj"] if row["kind"] == "store" else None,
                              orders=[int(x) for x in request.POST.getlist("orders") if x.isdigit()])
                messages.success(request, f"سُجّلت التسوية ✔ {CUR.fmt(st.amount)} إلى {box.name}")
            elif op == "cancel":
                if not owner:
                    raise PermissionDenied
                O.cancel_settlement(get_object_or_404(Settlement, pk=request.POST.get("pk") or 0), request.user)
                messages.success(request, "أُلغيت التسوية بقيد عكسي")
        except (ValidationError, InvalidOperation) as e:
            _errs(request, e)
        return redirect("shipping_settle")
    pick = request.GET.get("p", "")
    sel = next((r for r in rows if str(r["partner"].pk) == pick), None)
    open_orders = list(OnlineOrder.objects.filter(payer=sel["partner"], settlement__isnull=True, status="delivered").order_by("closed_at")[:200]) if sel else []
    return render(request, "online/settle.html", dict(rows=rows, sel=sel, open_orders=open_orders, owner=owner, today=timezone.localdate(),
                                                      boxes=CashBox.objects.filter(active=True).order_by("order", "id"),
                                                      done=Settlement.objects.select_related("box", "partner")[:60]))

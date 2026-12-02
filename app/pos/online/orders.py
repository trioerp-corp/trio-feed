"""Online orders inside Trio: the pipeline جديد ← قيد التجهيز ← تم الشحن ← تم التسليم / مرتجع / ملغى, and their ledger.

STOCK — reserved at import, deducted at shipping (the safe choice): an imported order takes nothing out of the store yet,
but the pieces are counted as reserved — the platforms are sent «stock − reserved − margin» and the till's size picker
shows the same — so no piece is sold twice. Cancelling before shipping just frees them. Shipping posts the stock issue
(average cost, like a till sale); a return brings the pieces back at the cost they left with.

MONEY — the sale is posted when the order leaves (shipping), like any delivered sale:
  Dr «مستحقات الطلبات الأونلاين» (partner = who will pay: the shipping company for cash on delivery, the payment gateway /
     platform for an order paid online, or the business's own delivery person)
  Cr «المبيعات» (net of VAT, cost centre of the branch) · Cr «ضريبة القيمة المضافة» · Cr «إيرادات الشحن» (the customer's
     shipping fee) — prices are what the customer paid (VAT inside, like the till's default).
  COGS: Dr «تكلفة المبيعات» / Cr «المخزون» through the stock issue.
  Delivered: nothing to post — for COD the company now holds the cash (marked «حُصِّل»), still owed by it.
  Remittance («تسوية»): Dr the bank / wallet / drawer + Dr «مصاريف الشحن والتحصيل» (what it kept) / Cr the receivable.
  Return (refused at the door or returned later): the sale entry is reversed (the receivable goes back down) and the stock
     comes back; money already given back to the customer from a drawer: Dr the receivable / Cr that drawer.
"""
import datetime as dt
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Sum
from django.utils import timezone

from core.models import CompanySettings
from inventory import services as INV
from inventory.models import Item, StockMove, StockMoveLine
from ledger import services as L
from ledger.models import Account, JournalLine, Partner

from . import catalog
from .models import OPEN, Carrier, Listing, OnlineOrder, OnlineOrderLine, Settlement, Store, SyncLog

RECV, FEES, SHIP_REV = "1203010103", "3202010132", "4101010103"
SALES, VAT_OUT, COGS = "4101010101", "2301040301", "3101010101"
Z = Decimal(0)
NEXT = {"new": ("preparing", "shipped", "cancelled"), "preparing": ("shipped", "cancelled", "new"), "shipped": ("delivered", "returned"),
        "delivered": ("returned",), "returned": (), "cancelled": ()}


# ---------------------------------------------------------------- accounts / partners (made on first use)
def receivable():
    acc = Account.objects.filter(code=RECV).first()
    return acc or Account.objects.create(code=RECV, name="مستحقات الطلبات الأونلاين (شركات الشحن وبوابات الدفع)", parent=Account.objects.get(code="12030101"),
                                         level=6, is_postable=True, account_type="asset", normal_balance="debit", report="balance_sheet",
                                         cash_flow_category="operating", is_partner_control=True)


def fees_account():
    acc = Account.objects.filter(code=FEES).first()
    return acc or Account.objects.create(code=FEES, name="مصاريف الشحن والتحصيل (الطلبات الأونلاين)", parent=Account.objects.get(code="32020101"), level=6,
                                         is_postable=True, account_type="expense", normal_balance="debit", report="profit_loss",
                                         cash_flow_category="operating", dim1_policy="optional")


def shipping_revenue():
    acc = Account.objects.filter(code=SHIP_REV).first()
    return acc or Account.objects.create(code=SHIP_REV, name="إيرادات الشحن (الطلبات الأونلاين)", parent=Account.objects.get(code="41010101"), level=6,
                                         is_postable=True, account_type="income", normal_balance="credit", report="profit_loss",
                                         cash_flow_category="operating", dim1_policy="optional")


def _partner(obj, name):
    if obj.partner_id:
        return obj.partner
    p = Partner.objects.filter(kind="other", name=name).first() or Partner.objects.create(kind="other", name=name)
    obj.partner = p
    obj.save(update_fields=["partner"])
    return p


def store_partner(store):
    return _partner(store, f"بوابة الدفع — {store.name}"[:200])


def carrier_partner(c):
    return _partner(c, f"شركة الشحن — {c.name}"[:200])


def manual_prepaid_partner():
    name = "طلبات مدفوعة مقدمًا (يدوية)"
    return Partner.objects.filter(kind="other", name=name).first() or Partner.objects.create(kind="other", name=name)


def owed(partner):
    r = JournalLine.objects.filter(account__code=RECV, partner=partner, entry__state__in=["posted", "reversed"]).aggregate(d=Sum("debit"), c=Sum("credit"))
    return L.q2((r["d"] or Z) - (r["c"] or Z))


def log(level, kind, message, store=None, carrier=None, order=None):
    SyncLog.objects.create(level=level, kind=kind, message=str(message)[:400], store=store, carrier=carrier, order=order)


def _who(user):
    if not user or isinstance(user, str):
        return str(user or "")[:100]
    return (user.get_full_name() or user.username)[:100]


# ---------------------------------------------------------------- import (idempotent: one order per store + platform id)
def _match(store, ln):
    lst = Listing.objects.filter(store=store, variant_id=ln.get("variant_id") or "-").select_related("item").first() if store else None
    if lst and lst.item_id:
        return lst.item
    return catalog.find_item(ln.get("sku"), "")


@transaction.atomic
def ingest(store, o):
    """One normalised order from a platform → (OnlineOrder or None, created). An order already imported is only updated
    (a cancellation on the platform frees its reserved pieces); history (delivered / unpaid) is not imported."""
    ex = OnlineOrder.objects.select_for_update().filter(store=store, ext_id=o["ext_id"]).first()
    if ex:
        changed = ex.ext_status != o.get("ext_status", "")
        ex.ext_status = (o.get("ext_status") or "")[:40]
        if o["state"] == "cancelled" and ex.status in OPEN:
            ex.status, ex.reserved, ex.closed_at = "cancelled", False, timezone.now()
            ex.save()
            log("warn", "orders", f"الطلب {ex.number} أُلغي على المنصة — حُرّرت قطعه المحجوزة", store=store, order=ex)
        elif o["state"] == "cancelled" and ex.status == "shipped":
            ex.flags = _add_flag(ex.flags, "أُلغي على المنصة بعد الشحن — تابع المرتجع")
            ex.save()
        elif changed:
            ex.save(update_fields=["ext_status"])
        return ex, False
    if o["state"] != "open":
        return None, False
    s = CompanySettings.get()
    order = OnlineOrder(store=store, ext_id=o["ext_id"][:120], number=str(o.get("number") or o["ext_id"])[:60], ext_status=(o.get("ext_status") or "")[:40],
                        pay=o.get("pay") if o.get("pay") in ("cod", "prepaid") else "cod", customer=(o.get("customer") or "")[:150],
                        phone=(o.get("phone") or "")[:40], city=(o.get("city") or "")[:100], district=(o.get("district") or "")[:100],
                        address=(o.get("address") or "")[:400], note=(o.get("note") or "")[:400], shipping=L.q2(o.get("shipping") or Z),
                        discount=L.q2(o.get("discount") or Z), total=L.q2(o.get("total") or Z), placed_at=o.get("placed_at") or timezone.now(),
                        branch=(store.branch if store and store.branch_id else catalog.main_branch()), reserved=True,
                        raw={k: (str(v) if not isinstance(v, (str, int, float, bool, type(None), list, dict)) else v)
                             for k, v in o.items() if k != "lines"})
    try:
        with transaction.atomic():
            order.save()
    except IntegrityError:  # the same order arriving twice at the same moment
        return OnlineOrder.objects.get(store=store, ext_id=order.ext_id), False
    flags, sub = [], Z
    need = {}
    for ln in o.get("lines") or []:
        it = _match(store, ln)
        q, tot = Decimal(str(ln.get("qty") or 0)), L.q2(ln.get("total") or Z)
        OnlineOrderLine.objects.create(order=order, item=it, variant_id=str(ln.get("variant_id") or "")[:120], sku=str(ln.get("sku") or "")[:120],
                                       title=str(ln.get("title") or "")[:300], qty=q, price=L.q2(ln.get("price") or Z), total=tot)
        sub += tot
        if it is None:
            flags.append(f"«{ln.get('title') or ln.get('sku')}» غير مربوط بصنف")
        else:
            need[it] = need.get(it, Z) + q
    if need:
        wh = catalog.warehouse_of(store)
        from inventory.models import StockQuant

        res = catalog.reserved([i.pk for i in need])
        for it, q in need.items():
            have = (StockQuant.objects.filter(item=it, warehouse=wh).values_list("qty", flat=True).first() or Z) - res.get(it.pk, Z) + q
            if have < q:
                flags.append(f"رصيد «{it.name}» لا يكفي ({have.normalize():f})")
    order.subtotal = L.q2(sub)
    if not order.total:
        order.total = L.q2(sub + order.shipping - order.discount)
    order.flags = "؛ ".join(flags)[:400]
    order.save()
    log("warn" if flags else "ok", "orders", f"طلب جديد {order.number} — {order.total} {s.base_currency}" + (f" ({order.flags})" if flags else ""),
        store=store, order=order)
    return order, True


def _add_flag(flags, text):
    parts = [x for x in (flags or "").split("؛ ") if x]
    if text not in parts:
        parts.append(text)
    return "؛ ".join(parts)[:400]


@transaction.atomic
def manual(data, user=None):
    """A phone / WhatsApp / social-media order typed in Trio (no platform): the same pipeline, stock and shipping."""
    lines = []
    for x in data.get("lines") or []:
        it = Item.objects.filter(pk=x.get("item")).first()
        q = Decimal(str(x.get("qty") or 0))
        if not it or q <= 0:
            continue
        if it.variant_of_id is None and isinstance((it.extra or {}).get("grid"), dict):
            raise ValidationError(f"«{it.name}» صنف بمقاسات وألوان — اختر المقاس واللون")
        p = Decimal(str(x.get("price") or catalog.online_price(it) or 0))
        lines.append(dict(item=it, qty=q, price=L.q2(p), total=L.q2(q * p)))
    if not lines:
        raise ValidationError("أضف صنفًا واحدًا على الأقل")
    if not str(data.get("customer") or "").strip() or not str(data.get("phone") or "").strip():
        raise ValidationError("اكتب اسم العميل وهاتفه")
    n = OnlineOrder.objects.filter(store__isnull=True).count() + 1
    while OnlineOrder.objects.filter(store__isnull=True, ext_id=f"M-{n}").exists():
        n += 1
    ship, disc = L.q2(Decimal(str(data.get("shipping") or 0))), L.q2(Decimal(str(data.get("discount") or 0)))
    sub = sum((x["total"] for x in lines), Z)
    if ship < 0 or disc < 0 or disc > sub:
        raise ValidationError("الشحن أو الخصم غير صحيح")
    order = OnlineOrder.objects.create(store=None, ext_id=f"M-{n}", number=f"M-{n}", pay="prepaid" if data.get("pay") == "prepaid" else "cod",
                                       customer=str(data["customer"]).strip()[:150], phone=str(data["phone"]).strip()[:40],
                                       city=str(data.get("city") or "")[:100], district=str(data.get("district") or "")[:100],
                                       address=str(data.get("address") or "")[:400], note=str(data.get("note") or "")[:400],
                                       subtotal=sub, shipping=ship, discount=disc, total=sub + ship - disc, placed_at=timezone.now(),
                                       branch=catalog.main_branch(), reserved=True)
    for x in lines:
        OnlineOrderLine.objects.create(order=order, item=x["item"], title=x["item"].name, sku=x["item"].barcode, qty=x["qty"], price=x["price"], total=x["total"])
    log("ok", "orders", f"طلب يدوي {order.number} — {order.total}", order=order)
    return order


# ---------------------------------------------------------------- the pipeline
def _check_move(order, to):
    if to not in NEXT.get(order.status, ()):
        raise ValidationError(f"لا يمكن نقل الطلب من «{order.get_status_display()}» إلى «{dict(OnlineOrder._meta.get_field('status').choices)[to]}»")


def _queue(order, status, info=None):
    if order.store_id:
        order.outbox = list(order.outbox or []) + [dict(s=status, **(info or {}))]


@transaction.atomic
def prepare(order, user=None):
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    _check_move(order, "preparing")
    order.status = "preparing"
    _queue(order, "preparing")
    order.save()
    return order


@transaction.atomic
def back_to_new(order, user=None):
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    _check_move(order, "new")
    order.status = "new"
    order.save(update_fields=["status"])
    return order


@transaction.atomic
def cancel(order, reason="", user=None, from_platform=False):
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    _check_move(order, "cancelled")
    order.status, order.reserved, order.closed_at = "cancelled", False, timezone.now()
    if not from_platform:
        _queue(order, "cancelled")
    if reason:
        order.note = (order.note + " — إلغاء: " + reason)[:400]
    order.save()
    log("ok", "status", f"أُلغي الطلب {order.number} وحُرّرت قطعه المحجوزة", store=order.store, order=order)
    return order


def set_line_item(line, item):
    if line.order.status not in OPEN:
        raise ValidationError("لا يُعدّل صنف طلب شُحن")
    if item.variant_of_id is None and isinstance((item.extra or {}).get("grid"), dict):
        raise ValidationError("اختر المقاس واللون")
    line.item = item
    line.save(update_fields=["item"])
    if line.order.store_id and line.variant_id:  # remember it: the next orders of this product link by themselves
        lst = Listing.objects.filter(store=line.order.store, variant_id=line.variant_id, item__isnull=True).first()
        if lst:
            catalog.link(lst, item)
    o = line.order
    if not o.lines.filter(item__isnull=True).exists():
        o.flags = "؛ ".join(x for x in (o.flags or "").split("؛ ") if "غير مربوط" not in x)
        o.save(update_fields=["flags"])
    return line


def _payer(order, carrier):
    if order.pay == "prepaid":
        return store_partner(order.store) if order.store_id else manual_prepaid_partner()
    return carrier_partner(carrier)


def _vat_split(order, s):
    """VAT inside the goods (per item rate, like the till), the discount spread on the goods."""
    goods = sum((ln.total for ln in order.lines.all()), Z)
    disc = min(order.discount, goods)
    vat = Z
    for ln in order.lines.select_related("item"):
        share = ln.total - (disc * ln.total / goods if goods else Z)
        rate = ln.item.vat_rate if ln.item and ln.item.vat_rate is not None else s.default_vat_rate
        vat += share * rate / (100 + rate) if rate else Z
    return L.q2(goods - disc), L.q2(vat)


@transaction.atomic
def ship(order, carrier, awb="", ref="", user=None, info=None):
    """The order leaves: stock out, the sale posted, the payer owes it, the platform told (with the tracking number)."""
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    _check_move(order, "shipped")
    if order.lines.filter(item__isnull=True).exists():
        raise ValidationError("اربط كل بنود الطلب بأصناف Trio قبل الشحن")
    s = CompanySettings.get()
    branch = order.branch or catalog.main_branch()
    payer = _payer(order, carrier)
    day = timezone.localdate()
    goods, vat = _vat_split(order, s)
    ship_fee = L.q2(order.shipping)
    total = L.q2(goods + ship_fee)
    if total != order.total:  # the platform's total wins; a piastre of rounding goes to the goods
        goods += L.q2(order.total) - total
        total = L.q2(order.total)
    cc = branch.cost_center if branch else None
    lines = [dict(account=receivable(), partner=payer, debit=total, description=f"طلب أونلاين {order.number}")]
    if goods - vat:
        lines.append(dict(account=Account.objects.get(code=SALES), credit=goods - vat, dim1=cc, description=f"مبيعات أونلاين {order.number}"))
    if vat:
        lines.append(dict(account=Account.objects.get(code=VAT_OUT), credit=vat, description=f"ضريبة القيمة المضافة — طلب أونلاين {order.number}"))
    if ship_fee:
        lines.append(dict(account=shipping_revenue(), credit=ship_fee, dim1=cc, description=f"شحن طلب {order.number}"))
    if total > 0:
        order.sale_entry = L.create_entry("SI", day, f"طلب أونلاين {order.number} — {order.customer}", lines, source=f"online.order:{order.pk}",
                                          legacy_ref=order.number, user=user if user and not isinstance(user, str) else None)
    wh = branch.warehouse if branch else catalog.warehouse_of()
    move = StockMove.objects.create(kind="issue", date=day, warehouse=wh, description=f"طلب أونلاين {order.number}", legacy_number=order.number)
    cogs = Account.objects.get(code=COGS)
    for ln in order.lines.select_related("item"):
        if ln.item.item_type == "stock" and ln.qty > 0:
            StockMoveLine.objects.create(move=move, item=ln.item, qty=ln.qty, dim1=cc, account=cogs)
    if move.lines.exists():
        INV.post_move(move, allow_negative=True)
        order.sale_move = move
        for ml in move.lines.all():
            OnlineOrderLine.objects.filter(order=order, item=ml.item, cost__isnull=True).update(cost=(ml.value / ml.qty) if ml.qty else Z)
    else:
        move.delete()
    order.status, order.reserved, order.carrier, order.payer, order.shipped_at = "shipped", False, carrier, payer, timezone.now()
    order.awb, order.ship_ref = (awb or "")[:60], (ref or "")[:80]
    _queue(order, "shipped", dict(awb=order.awb, company=carrier.name, **(info or {})))
    order.save()
    log("ok", "ship", f"شُحن الطلب {order.number} مع {carrier.name}" + (f" — بوليصة {order.awb}" if order.awb else ""), store=order.store, carrier=carrier, order=order)
    return order


@transaction.atomic
def deliver(order, user=None, note=""):
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    _check_move(order, "delivered")
    order.status, order.closed_at = "delivered", timezone.now()
    if order.pay == "cod":
        order.cod_collected = True
    _queue(order, "delivered")
    order.save()
    log("ok", "status", f"سُلّم الطلب {order.number}" + (f" — حصّلت {order.carrier.name} {order.total}" if order.pay == "cod" and order.carrier_id else "")
        + (f" ({note})" if note else ""), store=order.store, carrier=order.carrier, order=order)
    return order


@transaction.atomic
def return_order(order, user=None, refund_box=None, reason=""):
    """Refused at the door / returned by the customer: the sale reversed, the pieces back in the store."""
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    _check_move(order, "returned")
    day = timezone.localdate()
    u = user if user and not isinstance(user, str) else None
    if order.sale_entry_id and order.sale_entry.state == "posted":
        order.return_entry = L.reverse(order.sale_entry, date=day, reason=f"مرتجع طلب أونلاين {order.number}" + (f" — {reason}" if reason else ""), user=u)
    if order.sale_move_id:
        branch = order.branch or catalog.main_branch()
        mv = StockMove.objects.create(kind="return", date=day, warehouse=order.sale_move.warehouse, description=f"مرتجع طلب أونلاين {order.number}",
                                      legacy_number=order.number)
        cogs = Account.objects.get(code=COGS)
        for ml in order.sale_move.lines.all():
            StockMoveLine.objects.create(move=mv, item=ml.item, qty=ml.qty, unit_cost=(ml.value / ml.qty) if ml.qty else None, account=cogs,
                                         dim1=branch.cost_center if branch else ml.dim1)
        INV.post_move(mv, allow_negative=True)
        order.return_move = mv
    if refund_box is not None and order.payer_id and order.total:
        # the customer got the money back here (cash / wallet): the payer still owes it to the business
        L.create_entry("JV", day, f"رد مبلغ طلب أونلاين {order.number} للعميل", [
            dict(account=receivable(), partner=order.payer, debit=order.total, description=f"رد مبلغ {order.number}"),
            dict(account=refund_box.account, credit=order.total, description=f"رد مبلغ {order.number} للعميل")], source=f"online.refund:{order.pk}", user=u)
    order.status, order.closed_at, order.cod_collected = "returned", timezone.now(), order.cod_collected and refund_box is not None
    _queue(order, "returned")
    order.save()
    log("warn", "status", f"مرتجع الطلب {order.number} — رجعت القطع للمخزن وعُكس قيد البيع", store=order.store, carrier=order.carrier, order=order)
    return order


# ---------------------------------------------------------------- settlements: what each company / gateway owes, and its transfers
def owed_rows():
    rows = []
    for c in Carrier.objects.all():
        if c.partner_id or c.orders.exists():
            p = carrier_partner(c)
            rows.append(dict(kind="carrier", obj=c, name=c.name, partner=p, owed=owed(p),
                             collected=c.orders.filter(pay="cod", cod_collected=True, settlement__isnull=True, status="delivered").aggregate(t=Sum("total"))["t"] or Z,
                             on_road=c.orders.filter(status="shipped", pay="cod").aggregate(t=Sum("total"))["t"] or Z))
    for st in Store.objects.all():
        if st.partner_id or st.orders.filter(pay="prepaid").exists():
            p = store_partner(st)
            rows.append(dict(kind="store", obj=st, name=f"بوابة الدفع — {st.name}", partner=p, owed=owed(p), collected=Z, on_road=Z))
    mp = Partner.objects.filter(kind="other", name="طلبات مدفوعة مقدمًا (يدوية)").first()
    if mp:
        rows.append(dict(kind="manual", obj=None, name=mp.name, partner=mp, owed=owed(mp), collected=Z, on_road=Z))
    return rows


@transaction.atomic
def settle(partner, amount, box, fees=0, date=None, note="", user=None, carrier=None, store=None, orders=()):
    amount, fees = L.q2(Decimal(str(amount or 0))), L.q2(Decimal(str(fees or 0)))
    if amount < 0 or fees < 0 or amount + fees <= 0:
        raise ValidationError("اكتب المبلغ المحوَّل")
    date = date or timezone.localdate()
    desc = f"تسوية {partner.name}" + (f" — {note}" if note else "")
    lines = []
    if amount:
        lines.append(dict(account=box.account, debit=amount, description=desc))
    if fees:
        lines.append(dict(account=fees_account(), debit=fees, description=f"رسوم {partner.name}"))
    lines.append(dict(account=receivable(), partner=partner, credit=amount + fees, description=desc))
    st = Settlement.objects.create(partner=partner, carrier=carrier, store=store, date=date, amount=amount, fees=fees, box=box,
                                   note=(note or "")[:200], by=_who(user))
    st.entry = L.create_entry("JV", date, desc, lines, source=f"online.settle:{st.pk}", user=user if user and not isinstance(user, str) else None)
    st.save(update_fields=["entry"])
    if orders:
        OnlineOrder.objects.filter(pk__in=[o.pk if hasattr(o, "pk") else o for o in orders], payer=partner).update(settlement=st)
    log("ok", "settle", f"تسوية {partner.name}: {amount}" + (f" + رسوم {fees}" if fees else ""), carrier=carrier, store=store)
    return st


@transaction.atomic
def cancel_settlement(st, user=None):
    st = Settlement.objects.select_for_update().get(pk=st.pk)
    if st.cancelled:
        raise ValidationError("ملغاة بالفعل")
    if st.entry_id and st.entry.state == "posted":
        L.reverse(st.entry, date=timezone.localdate(), reason="إلغاء تسوية", user=user if user and not isinstance(user, str) else None)
    st.cancelled = True
    st.save(update_fields=["cancelled"])
    st.orders.update(settlement=None)
    return st


# ---------------------------------------------------------------- reports per channel
def channels(start, end):
    """Sales per channel: the shop (the till) and each online store / manual orders (shipped in the period, net of returns)."""
    from pos.models import Order

    out = []
    shop = Order.objects.filter(cancelled=False, created_at_device__date__gte=start, created_at_device__date__lte=end)
    n = sales = Z
    for o in shop.only("total", "is_return"):
        sg = -1 if o.is_return else 1
        n += sg
        sales += sg * o.total
    out.append(dict(name="المنشأة (نقطة البيع)", n=int(n), sales=sales, returns=Z, net=sales, cogs=None))
    groups = [(st.name, dict(store=st)) for st in Store.objects.all()] + [("طلبات يدوية (هاتف / واتساب)", dict(store__isnull=True))]
    for name, f in groups:
        sh = OnlineOrder.objects.filter(shipped_at__date__gte=start, shipped_at__date__lte=end, **f)
        ret = OnlineOrder.objects.filter(status="returned", closed_at__date__gte=start, closed_at__date__lte=end, shipped_at__isnull=False, **f)
        s1 = sh.aggregate(t=Sum("total"))["t"] or Z
        r1 = ret.aggregate(t=Sum("total"))["t"] or Z
        if not (sh.exists() or ret.exists() or "store" in f):
            continue
        cost = sum(((ln.cost or Z) * ln.qty for ln in OnlineOrderLine.objects.filter(order__in=sh)), Z)
        out.append(dict(name=name, n=sh.count(), sales=s1, returns=r1, net=s1 - r1, cogs=L.q2(cost),
                        open=OnlineOrder.objects.filter(status__in=OPEN, **f).count()))
    return out


def counts():
    from django.db.models import Count

    return dict(OnlineOrder.objects.values_list("status").annotate(n=Count("id")))


def since_days(days):
    return timezone.localdate() - dt.timedelta(days=days)

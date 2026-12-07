"""1.28 offers by branch / weekday / hour, and offers on the whole invoice (automatic or by coupon).

The till applies them offline from the catalog (a coupon code travels only as a hash); at sync the program checks each one again
against the branch and the till's own clock, so an offer is never counted as a manual discount — and what the offer does not
explain is (the usual cap and approval apply).
"""
import hashlib
from decimal import Decimal

from django.utils import timezone

Z = Decimal(0)
SALT = "trio-coupon/v1:"


def norm_code(c):
    return "".join(str(c or "").split()).upper()[:30]


def code_hash(c):
    return hashlib.sha256((SALT + norm_code(c)).encode()).hexdigest()[:24]


def local(when):
    when = when or timezone.now()
    return timezone.localtime(when) if timezone.is_aware(when) else when


def when_ok(o, when, branch=None):
    """Is offer `o` (Promotion or InvoiceOffer) on at local datetime `when` in `branch`?"""
    if not o.active:
        return False
    if o.branch_id and branch is not None and o.branch_id != getattr(branch, "pk", branch):
        return False
    d = when.date()
    if not (o.start <= d <= o.end):
        return False
    if o.days and str(when.weekday()) not in o.days:
        return False
    if o.t_from and o.t_to:
        t = when.time().replace(second=0, microsecond=0)
        if o.t_from <= o.t_to:
            return o.t_from <= t < o.t_to
        return t >= o.t_from or t < o.t_to  # 22:00 → 02:00
    return True


def _hm(t):
    return t.strftime("%H:%M") if t else ""


def rule(o):
    """The till's copy of the when-rule."""
    return {"wd": o.days or "", "tf": _hm(o.t_from), "tt": _hm(o.t_to), **({"br": o.branch_id} if o.branch_id else {})}


def item_promos(branch, day):
    from .models import Promotion

    qs = Promotion.objects.filter(active=True, end__gte=day).select_related("item")
    if branch is not None:
        qs = qs.filter(_branch_q(branch))
    return [{"item": p.item.code, "kind": p.kind, "name": p.name, "value": str(p.value), "min_qty": str(p.min_qty), "free_qty": str(p.free_qty),
             "start": p.start.isoformat(), "end": p.end.isoformat(), **rule(p)} for p in qs]


def _branch_q(branch):
    from django.db.models import Q

    return Q(branch__isnull=True) | Q(branch=branch)


def inv_offers(branch, day):
    from .models import InvoiceOffer

    qs = InvoiceOffer.objects.filter(active=True, end__gte=day)
    if branch is not None:
        qs = qs.filter(_branch_q(branch))
    return [{"id": o.pk, "name": o.name, "kind": o.kind, "value": str(o.value), "min": str(o.min_total), "max": str(o.max_disc),
             "start": o.start.isoformat(), "end": o.end.isoformat(), **({"h": code_hash(o.code)} if o.code else {}), **rule(o)} for o in qs]


def amount(o, base):
    """The discount offer `o` gives an invoice of `base` (goods after the item offers)."""
    if base < o.min_total or base <= 0:
        return Z
    d = base * o.value / 100 if o.kind == "percent" else o.value
    if o.kind == "percent" and o.max_disc > 0:
        d = min(d, o.max_disc)
    return min(base, d).quantize(Decimal("0.01"))


def uses(o, exclude=None):
    from .models import Order

    return Order.objects.filter(cancelled=False, is_return=False, raw__off__id=o.pk, raw__off__ok=True).exclude(pk=exclude).count()


def check(data, is_return, branch, when, base, pk=None):
    """The invoice offer on this sale. Returns (approved amount, flag). Cleans data["off"].
    An offer the program no longer agrees with is not posted as an offer: its amount stays a manual discount (cap / approval)."""
    from .models import InvoiceOffer

    of = data.get("off") if isinstance(data.get("off"), dict) else None
    if of is None:
        return Z, ""
    if is_return:
        data.pop("off", None)
        return Z, ""
    try:
        amt = Decimal(str(of.get("amt") or 0)).quantize(Decimal("0.01"))
        oid = int(of.get("id"))
    except Exception:  # noqa: BLE001 — a broken till field
        data.pop("off", None)
        return Z, ""
    code = norm_code(of.get("code"))
    clean = {"id": oid, "n": str(of.get("n") or "")[:100], "amt": str(amt), "ok": False, **({"code": code} if code else {})}
    data["off"] = clean
    o = InvoiceOffer.objects.filter(pk=oid).first()
    if o is None:
        return Z, "عرض الفاتورة غير موجود — احتُسب خصمًا يدويًا"
    if o.code and norm_code(o.code) != code:
        return Z, f"كود الكوبون غير صحيح لعرض «{o.name}» — احتُسب خصمًا يدويًا"
    if not when_ok(o, local(when), branch):
        return Z, f"عرض «{o.name}» لم يكن ساريًا وقت البيع — احتُسب خصمًا يدويًا"
    cap = amount(o, base)
    if amt <= 0 or amt > cap + Decimal("0.01"):
        return Z, f"خصم عرض «{o.name}» {amt} أكبر من المستحق {cap} — احتُسب خصمًا يدويًا"
    clean["ok"] = True
    clean["n"] = o.name
    flag = ""
    if o.max_uses and uses(o, exclude=pk) >= o.max_uses:  # sold offline at two tills: the sale stands, the owner sees it
        flag = f"⚠ الكوبون «{o.code or o.name}» تخطى عدد مرات الاستخدام ({o.max_uses})"
    return min(amt, cap), flag

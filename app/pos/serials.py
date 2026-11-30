"""1.26.2 — devices sold one by one (mobiles, computers, appliances): the till asks for each unit's IMEI / serial,
prints it on the receipt and the sale keeps it (OrderLine.serial)."""
from core.models import CompanySettings

DEVICE_CATS = {"موبايلات", "لابتوب", "كمبيوتر وشاشات", "ثلاجات وديب فريزر", "غسالات", "بوتاجازات", "تكييفات", "شاشات"}
SERIAL_ACTS = {"mobiles": "imei", "computers": "sn", "appliances": "sn"}


def _act(s=None):
    from core.activities import current

    try:
        return (current(s or CompanySettings.get()) or {}).get("key")
    except Exception:  # noqa: BLE001 — never block a sale over the activity lookup
        return None


def kind(item, act=None):
    """"imei" (15 digits), "sn" (any serial) or "" — a stock device of a mobiles / computers / appliances shop: its category is a
    device category, or the item card carries a serial / IMEI."""
    k = SERIAL_ACTS.get(act if act is not None else _act())
    if not k or item.item_type != "stock":
        return ""
    cat = getattr(getattr(item, "category", None), "name", "") or ""
    if cat in DEVICE_CATS or str((item.extra or {}).get("serial") or "").strip():
        return k
    return ""


def luhn_ok(d):
    if len(d) != 15 or not d.isdigit():
        return False
    s = 0
    for i, ch in enumerate(reversed(d)):
        n = int(ch) * (2 if i % 2 else 1)
        s += n - 9 if n > 9 else n
    return s % 10 == 0


def decorate(out, s=None):
    """Marks the till items that need a serial at sale: row["sn"] = "imei" | "sn"."""
    from inventory.models import Item

    act = _act(s)
    if act not in SERIAL_ACTS:
        return out
    items = {i.code: i for i in Item.objects.filter(code__in=[r["code"] for r in out["items"]]).select_related("category")}
    for row in out["items"]:
        it = items.get(row["code"])
        k = kind(it, act) if it else ""
        if k:
            row["sn"] = k
    return out

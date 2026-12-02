"""Which items show where (the owner decides), what the platforms may sell, and the links between Trio items and the
platform's products.

- Every sellable item (a simple item, or one size × colour of a product) has flags: «يظهر في نقطة البيع» (default yes),
  «يُعرض أونلاين» (default no), an optional online price and safety margin. Setting them on a product with sizes sets all
  its sizes / colours. An item shown online only never reaches the till.
- What a platform may sell = the branch's stock − what open online orders reserved − the safety margin (never below 0).
  An item that is not shown online is sent as 0 (it cannot be ordered there).
"""
import re
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q, Sum

from inventory.models import Item, ItemCategory, StockQuant

from .models import OPEN, ItemFlag, Listing, OnlineOrderLine

Z = Decimal(0)


def sellables():
    """Items that can be sold one by one: simple stock items and each size × colour (never a product's parent row)."""
    return Item.objects.filter(active=True, item_type="stock").exclude(extra__has_key="grid")


def flags_for(ids):
    return {f.item_id: f for f in ItemFlag.objects.filter(item_id__in=list(ids))}


def is_online(item, fl=None):
    f = fl if fl is not None else ItemFlag.objects.filter(item=item).first()
    return bool(f and f.online)


def online_price(item, fl=None):
    f = fl if fl is not None else ItemFlag.objects.filter(item=item).first()
    p = f.online_price if f and f.online_price is not None else item.sale_price
    return p


def hidden_at_till():
    """Item ids the till must not show (online-only). A product whose every size / colour is hidden is hidden too."""
    ids = set(ItemFlag.objects.filter(at_pos=False).values_list("item_id", flat=True))
    if not ids:
        return set()
    parents = set(Item.objects.filter(pk__in=ids, variant_of__isnull=False).values_list("variant_of_id", flat=True))
    for p in parents:
        kids = set(Item.objects.filter(variant_of_id=p, active=True).values_list("pk", flat=True))
        if kids and kids <= ids:
            ids.add(p)
    return ids


def _targets(items):
    """A product with sizes stands for all its sizes / colours."""
    out = []
    for it in items:
        if it.variant_of_id is None and isinstance((it.extra or {}).get("grid"), dict):
            out += list(it.sizes.filter(active=True))
        else:
            out.append(it)
    return out


@transaction.atomic
def set_flags(items, at_pos=None, online=None, price="keep", buffer="keep"):
    """Bulk: None / "keep" leaves a value as it is. Refuses to hide an item everywhere (neither at the till nor online)."""
    n = 0
    for it in _targets(items):
        f, _ = ItemFlag.objects.get_or_create(item=it)
        if at_pos is not None:
            f.at_pos = bool(at_pos)
        if online is not None:
            f.online = bool(online)
        if price != "keep":
            f.online_price = price
        if buffer != "keep":
            f.buffer = buffer
        if not f.at_pos and not f.online:
            raise ValidationError(f"«{it.name}» لن يظهر في أي مكان — اختر نقطة البيع أو الأونلاين على الأقل")
        f.save()
        n += 1
    return n


def bulk_rows(cat=None, size="", color="", q="", where=""):
    """The bulk page: every sellable item with its flags, stock and filters."""
    qs = sellables().select_related("category", "variant_of").order_by("category__name", "variant_of__name", "name")
    if cat:
        qs = qs.filter(Q(category_id=cat) | Q(variant_of__category_id=cat))
    if size:
        qs = qs.filter(extra__size=size)
    if color:
        qs = qs.filter(extra__color=color)
    if q:
        for w in str(q).split():
            qs = qs.filter(Q(name__icontains=w) | Q(barcode=w) | Q(code=w))
    rows = list(qs[:2000])
    fl = flags_for(r.pk for r in rows)
    res = reserved({r.pk for r in rows})
    out = []
    for r in rows:
        f = fl.get(r.pk)
        on, pos = bool(f and f.online), (f.at_pos if f else True)
        if where == "online" and not on or where == "pos_only" and on or where == "online_only" and not (on and not pos):
            continue
        out.append(dict(item=r, online=on, at_pos=pos, price=f.online_price if f else None, buffer=f.buffer if f else None,
                        size=(r.extra or {}).get("size", ""), color=(r.extra or {}).get("color", ""), reserved=res.get(r.pk, Z)))
    return out


def filters():
    vals = Item.objects.filter(active=True, variant_of__isnull=False).values_list("extra", flat=True)
    sizes, colors = [], []
    for x in vals:
        x = x or {}
        if x.get("size") and x["size"] not in sizes:
            sizes.append(x["size"])
        if x.get("color") and x["color"] not in colors:
            colors.append(x["color"])
    return dict(sizes=sizes, colors=colors, cats=ItemCategory.objects.order_by("name"))


# ---------------------------------------------------------------- stock that may be sold online
def reserved(item_ids=None, branch=None):
    qs = OnlineOrderLine.objects.filter(order__status__in=OPEN, order__reserved=True, item__isnull=False)
    if item_ids is not None:
        qs = qs.filter(item_id__in=list(item_ids))
    if branch is not None:
        qs = qs.filter(Q(order__branch=branch) | Q(order__branch__isnull=True))
    return {r["item_id"]: r["q"] or Z for r in qs.values("item_id").annotate(q=Sum("qty"))}


def main_branch():
    from pos.models import Branch

    return Branch.objects.filter(active=True).order_by("pk").first()


def warehouse_of(store=None, branch=None):
    b = branch or (store.branch if store and store.branch_id else None) or main_branch()
    if b:
        return b.warehouse
    from inventory.models import Warehouse

    return Warehouse.objects.filter(active=True).order_by("pk").first()


def available(items, store=None):
    """{item id: whole pieces the platform may sell}."""
    items = list(items)
    if not items:
        return {}
    wh = warehouse_of(store)
    here = dict(StockQuant.objects.filter(warehouse=wh, item_id__in=[i.pk for i in items]).values_list("item_id", "qty"))
    res = reserved([i.pk for i in items], store.branch if store and store.branch_id else None)
    fl = flags_for(i.pk for i in items)
    out = {}
    for i in items:
        f = fl.get(i.pk)
        if not (f and f.online) or not i.active:
            out[i.pk] = 0
            continue
        buf = f.buffer if f.buffer is not None else (store.buffer if store else 0)
        out[i.pk] = max(0, int((here.get(i.pk, Z) - res.get(i.pk, Z) - buf).to_integral_value(rounding="ROUND_FLOOR")))
    return out


# ---------------------------------------------------------------- links between items and the platform's products
def _k(v):
    return re.sub(r"\s+", "", str(v or "")).lower()


def find_item(sku="", barcode=""):
    """The one Trio item whose barcode / code is this SKU or barcode (None when none or more than one)."""
    for v in (barcode, sku):
        v = str(v or "").strip()
        if not v:
            continue
        qs = list(sellables().filter(Q(barcode__iexact=v) | Q(code__iexact=v) | Q(extra__sku=v))[:2])
        if len(qs) == 1:
            return qs[0]
        if len(qs) > 1:
            return None
    return None


def refresh(store, conn=None):
    """Reads the platform's products into Listing rows (new ones are linked by SKU / barcode right away)."""
    from .platforms import connector

    conn = conn or connector(store)
    seen, made = set(), 0
    for v in conn.variants():
        lst, new = Listing.objects.get_or_create(store=store, variant_id=v["variant_id"], defaults=dict(product_id=v["product_id"]))
        lst.product_id, lst.inventory_id, lst.sku, lst.barcode = v["product_id"], v["inventory_id"] or "", v["sku"][:120], (v["barcode"] or "")[:120]
        lst.title, lst.price = v["title"][:300], v["price"]
        lst.qty = int(v["qty"]) if v.get("qty") not in (None, "") else None
        if lst.pushed_qty is not None and lst.qty is not None and lst.qty != lst.pushed_qty:
            lst.pushed_qty = None  # changed on the platform: Trio sends its number again
        lst.size, lst.color = (v.get("size") or "")[:60], (v.get("color") or "")[:60]
        lst.save()
        seen.add(lst.pk)
        made += new
    gone = Listing.objects.filter(store=store).exclude(pk__in=seen)
    gone_n = gone.count()
    gone.delete()
    auto = auto_map(store)
    return dict(read=len(seen), new=made, gone=gone_n, linked=auto)


def auto_map(store):
    """«ربط تلقائي بالـ SKU»: every unlinked product variant whose SKU / barcode is exactly one Trio item's barcode or code."""
    n = 0
    taken = set(Listing.objects.filter(store=store, item__isnull=False).values_list("item_id", flat=True))
    for lst in Listing.objects.filter(store=store, item__isnull=True):
        it = find_item(lst.sku, lst.barcode)
        if it and it.pk not in taken:
            lst.item, lst.how = it, "auto"
            lst.save(update_fields=["item", "how"])
            taken.add(it.pk)
            n += 1
    return n


def link(listing, item):
    if item is not None:
        if item.variant_of_id is None and isinstance((item.extra or {}).get("grid"), dict):
            raise ValidationError("اختر المقاس واللون، لا المنتج كله")
        other = Listing.objects.filter(store=listing.store, item=item).exclude(pk=listing.pk).first()
        if other:
            raise ValidationError(f"«{item.name}» مربوط بالفعل بـ«{other.title}» في نفس المتجر")
    listing.item, listing.how, listing.pushed_qty, listing.pushed_price = item, "manual" if item else "", None, None
    listing.save(update_fields=["item", "how", "pushed_qty", "pushed_price"])
    return listing


def _category():
    return ItemCategory.objects.filter(name="أخرى").first() or ItemCategory.objects.order_by("pk").first()


@transaction.atomic
def import_products(store, user=None):
    """One-time: the platform's unlinked products become Trio items (a product with sizes / colours → one product with its
    grid). Each new item is linked, shown online and at the till. No stock comes with it (Trio counts its own)."""
    from inventory import variants as VR
    from inventory.variants import _code, auto_barcode

    cat = _category()
    if cat is None:
        raise ValidationError("أضف تصنيفًا واحدًا على الأقل للأصناف أولًا")
    groups = {}
    for lst in Listing.objects.filter(store=store, item__isnull=True).order_by("id"):
        groups.setdefault(lst.product_id, []).append(lst)
    made = 0
    for pid, rows in groups.items():
        title = (rows[0].title.split(" / ")[0] or "منتج").strip()[:120]
        sized = [r for r in rows if r.size or r.color or len(rows) > 1]
        if sized:
            sizes = list(dict.fromkeys(_opt(r, "size") for r in rows if _opt(r, "size")))
            colors = list(dict.fromkeys(_opt(r, "color") for r in rows if _opt(r, "color")))
            if not sizes and not colors:
                sizes = [r.title.split(" / ", 1)[-1][:30] or str(i + 1) for i, r in enumerate(rows)]
                for r, s in zip(rows, sizes):
                    r._sz = s
            cells = {}
            for r in rows:
                key = (_opt(r, "size") or getattr(r, "_sz", ""), _opt(r, "color"))
                bc = r.barcode or r.sku
                cells[key] = dict(p=str(r.price or ""), b=bc if bc and not find_item(barcode=bc) else "")
            price = next((r.price for r in rows if r.price), None)
            name = _free_name(title)
            parent, _ = VR.save(name, cat, price, sizes=sizes, colors=colors, cells=cells, user=user, merge=True)
            for v in parent.sizes.all():
                k = ((v.extra or {}).get("size", ""), (v.extra or {}).get("color", ""))
                r = next((r for r in rows if (_opt(r, "size") or getattr(r, "_sz", ""), _opt(r, "color")) == k), None)
                if r:
                    link(r, v)
                    r.how = "import"
                    r.save(update_fields=["how"])
                    set_flags([v], at_pos=True, online=True)
                    made += 1
        else:
            r = rows[0]
            it = Item(code=_code(), name=_free_name(title), category=cat, unit="قطعة", sale_price=r.price, item_type="stock")
            bc = r.barcode or r.sku
            it.barcode = bc if bc and not find_item(barcode=bc) else ""
            it.save()
            if not it.barcode:
                it.barcode = auto_barcode(it.code)
                it.save(update_fields=["barcode"])
            link(r, it)
            r.how = "import"
            r.save(update_fields=["how"])
            set_flags([it], at_pos=True, online=True)
            made += 1
    return made


def _opt(r, k):
    return (getattr(r, k, "") or "")[:30]


def _free_name(name):
    from inventory import names

    base, n = name, 1
    while names.clash(name):
        n += 1
        name = f"{base} ({n})"
    return name

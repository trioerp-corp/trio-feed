"""1.28 «التجميعات» (kits) for shops with shelves: one item sold at one price that takes its parts out of the store —
a gift box, a school bundle, a phone + cover + charger offer. It is an item of type «recipe» with its parts (inventory.Recipe), so the
till, the stock and the cost work as for a café's menu item."""
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import redirect, render

from inventory.models import Item, ItemCategory, Recipe, RecipeLine

from .shop import num


def _can(request):
    if not (request.user.is_superuser or request.user.has_perm("inventory.change_item")):
        raise PermissionDenied


def kits():
    return Item.objects.filter(item_type="recipe", recipe__isnull=False, extra__kit=True).select_related("recipe").order_by("-active", "name")


@transaction.atomic
def save_kit(name, price, parts, barcode="", category=None, kit=None):
    """parts: [(Item, qty)] — stock items only, at least two units in all."""
    from .imports import category as get_cat, next_code

    name = (name or "").strip()[:150]
    if not name:
        raise ValidationError("اكتب اسم التجميعة")
    if price is None or price <= 0:
        raise ValidationError("اكتب سعر بيع التجميعة")
    parts = [(i, q) for i, q in parts if i is not None and q and q > 0]
    if not parts:
        raise ValidationError("أضف مكونات التجميعة")
    if any(i.item_type != "stock" for i, _ in parts):
        raise ValidationError("مكونات التجميعة أصناف مخزنية فقط")
    if sum(q for _, q in parts) < 2:
        raise ValidationError("التجميعة صنفان على الأقل (أو كمية 2 من صنف)")
    barcode = (barcode or "").strip()[:40]
    if barcode and Item.objects.filter(barcode=barcode).exclude(pk=getattr(kit, "pk", None)).exists():
        raise ValidationError(f"الباركود {barcode} مستخدم لصنف آخر")
    cat = category or get_cat("تجميعات", True)
    if kit is None:
        kit = Item(code=str(next_code(9001)), unit="تجميعة", item_type="recipe")
    kit.name, kit.sale_price, kit.barcode, kit.category, kit.active = name, price, barcode, cat, True
    kit.extra = {**(kit.extra or {}), "kit": True}
    kit.save()
    r, _ = Recipe.objects.get_or_create(item=kit, defaults=dict(target_margin=Decimal(0)))
    r.lines.all().delete()
    for i, q in parts:
        RecipeLine.objects.create(recipe=r, ingredient=i, qty=q)
    return kit


def cost(kit):
    return sum(((ln.ingredient.std_cost or Decimal(0)) * ln.qty for ln in kit.recipe.lines.select_related("ingredient")), Decimal(0))


@login_required
def page(request, pk=None):
    _can(request)
    kit = Item.objects.filter(pk=pk, item_type="recipe", extra__kit=True).first() if pk else None
    if request.method == "POST":
        if "toggle" in request.POST:
            k = Item.objects.filter(pk=request.POST["toggle"], extra__kit=True).first()
            if k:
                k.active = not k.active
                k.save(update_fields=["active"])
            return redirect("shop_kits")
        codes, qtys = request.POST.getlist("part"), request.POST.getlist("qty")
        parts = []
        for c, q in zip(codes, qtys):
            c = (c or "").strip()
            if not c:
                continue
            it = Item.objects.filter(code=c).first() or Item.objects.filter(barcode=c).first() or Item.objects.filter(name=c).first()
            if it is None:
                messages.error(request, f"الصنف «{c}» غير موجود")
                return redirect(request.path)
            parts.append((it, num(q) or Decimal(1)))
        try:
            k = save_kit(request.POST.get("name"), num(request.POST.get("price")), parts, request.POST.get("barcode", ""),
                         ItemCategory.objects.filter(pk=request.POST.get("category") or 0).first(), kit)
        except ValidationError as e:
            messages.error(request, e.messages[0])
            return redirect(request.path)
        messages.success(request, f"حُفظت التجميعة «{k.name}» — تظهر في الكاشير مع آخر تحديث للأصناف")
        return redirect("shop_kits")
    rows = [(k, cost(k)) for k in kits()]
    stock = Item.objects.filter(active=True, item_type="stock", variant_of__isnull=True).exclude(code="0").order_by("name").only("code", "name", "sale_price")
    lines = list(kit.recipe.lines.select_related("ingredient")) if kit else []
    return render(request, "ui/kits.html", dict(rows=rows, stock=stock, kit=kit, lines=lines, cats=ItemCategory.objects.order_by("name"),
                                                blanks=range(max(4, 8 - len(lines)))))

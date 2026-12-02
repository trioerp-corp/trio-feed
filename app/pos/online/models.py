"""1.27 — the online store and the shipping companies (see pos/online/__init__ docs in orders.py / sync.py)."""
from django.db import models

PLATFORMS = [("shopify", "Shopify"), ("woo", "WooCommerce"), ("easyorders", "EasyOrders")]
CARRIERS = [("bosta", "بوسطة"), ("mylerz", "مايلرز"), ("aramex", "أرامكس"), ("own", "مندوب التوصيل الخاص")]
STATUSES = [("new", "جديد"), ("preparing", "قيد التجهيز"), ("shipped", "تم الشحن"), ("delivered", "تم التسليم"),
            ("returned", "مرتجع"), ("cancelled", "ملغى")]
OPEN = ("new", "preparing")  # stock is reserved for these (deducted at shipping)


class Store(models.Model):
    """One online store of the business. The keys are typed by the owner and kept encrypted (pos.online.crypto) — they never
    leave this computer except to the platform itself."""

    platform = models.CharField("المنصة", max_length=12, choices=PLATFORMS)
    name = models.CharField("اسم المتجر", max_length=100)
    address = models.CharField("عنوان المتجر", max_length=300, blank=True)
    api_url = models.CharField("عنوان الواجهة البرمجية (للتجربة)", max_length=300, blank=True)
    secret = models.TextField("بيانات الدخول (مشفرة)", blank=True)
    branch = models.ForeignKey("pos.Branch", null=True, blank=True, on_delete=models.PROTECT, related_name="+", verbose_name="الفرع الذي يشحن")
    active = models.BooleanField("مفعّل", default=True)
    push_stock = models.BooleanField("إرسال المخزون", default=True)
    push_price = models.BooleanField("إرسال الأسعار", default=True)
    pull_orders = models.BooleanField("استقبال الطلبات", default=True)
    buffer = models.PositiveSmallIntegerField("هامش أمان لكل صنف", default=0)
    location = models.CharField("موقع المخزون على المنصة", max_length=120, blank=True)
    cursor = models.JSONField("آخر نقطة مزامنة", default=dict, blank=True)
    partner = models.ForeignKey("ledger.Partner", null=True, blank=True, on_delete=models.PROTECT, related_name="+", verbose_name="حساب بوابة الدفع")
    last_sync = models.DateTimeField("آخر مزامنة", null=True, blank=True)
    last_ok = models.DateTimeField("آخر مزامنة ناجحة", null=True, blank=True)
    status = models.CharField("الحالة", max_length=8, default="never")  # never / ok / error / off
    status_msg = models.CharField("آخر رسالة", max_length=300, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "متجر إلكتروني"
        verbose_name_plural = "المتاجر الإلكترونية"
        ordering = ["id"]

    def __str__(self):
        return self.name


class ItemFlag(models.Model):
    """Where an item / a size-colour shows: at the till, online, or both; its online price and safety margin. No row = the
    defaults (at the till, not online)."""

    item = models.OneToOneField("inventory.Item", on_delete=models.CASCADE, related_name="online_flag", verbose_name="الصنف")
    at_pos = models.BooleanField("يظهر في نقطة البيع", default=True)
    online = models.BooleanField("يُعرض أونلاين", default=False)
    online_price = models.DecimalField("سعر الأونلاين", max_digits=14, decimal_places=2, null=True, blank=True)
    buffer = models.PositiveSmallIntegerField("هامش أمان", null=True, blank=True)

    class Meta:
        verbose_name = "عرض الصنف"
        verbose_name_plural = "عرض الأصناف"


class Listing(models.Model):
    """A product variant on a platform and the Trio item it is linked to (by SKU / barcode, by hand, or made by an import)."""

    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name="listings")
    item = models.ForeignKey("inventory.Item", null=True, blank=True, on_delete=models.SET_NULL, related_name="listings")
    product_id = models.CharField(max_length=120)
    variant_id = models.CharField(max_length=120)
    inventory_id = models.CharField(max_length=120, blank=True)  # Shopify InventoryItem / EasyOrders taager codes
    sku = models.CharField(max_length=120, blank=True, db_index=True)
    barcode = models.CharField(max_length=120, blank=True)
    title = models.CharField(max_length=300, blank=True)
    size = models.CharField(max_length=60, blank=True)
    color = models.CharField(max_length=60, blank=True)
    price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    qty = models.IntegerField(null=True, blank=True)
    pushed_qty = models.IntegerField(null=True, blank=True)
    pushed_price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    how = models.CharField(max_length=8, blank=True)  # auto / manual / import
    seen = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("store", "variant_id")]
        ordering = ["title", "id"]


class Carrier(models.Model):
    kind = models.CharField("الشركة", max_length=8, choices=CARRIERS)
    name = models.CharField("الاسم", max_length=100)
    api_url = models.CharField("عنوان الواجهة البرمجية (للتجربة)", max_length=300, blank=True)
    secret = models.TextField("بيانات الدخول (مشفرة)", blank=True)
    sender = models.JSONField("بيانات الراسل", default=dict, blank=True)  # name, phone, city, address, district, country, account fields
    active = models.BooleanField("مفعّلة", default=True)
    partner = models.ForeignKey("ledger.Partner", null=True, blank=True, on_delete=models.PROTECT, related_name="+", verbose_name="الحساب")
    status = models.CharField(max_length=8, default="never")
    status_msg = models.CharField(max_length=300, blank=True)
    last_ok = models.DateTimeField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "شركة شحن"
        verbose_name_plural = "شركات الشحن"
        ordering = ["id"]

    def __str__(self):
        return self.name


class Settlement(models.Model):
    """Money a shipping company (COD it collected) or a payment gateway (orders paid online) transferred to the business."""

    partner = models.ForeignKey("ledger.Partner", on_delete=models.PROTECT, related_name="+", verbose_name="الجهة")
    carrier = models.ForeignKey(Carrier, null=True, blank=True, on_delete=models.PROTECT, related_name="settlements")
    store = models.ForeignKey(Store, null=True, blank=True, on_delete=models.PROTECT, related_name="settlements")
    date = models.DateField("التاريخ")
    amount = models.DecimalField("المبلغ المحوَّل", max_digits=14, decimal_places=2)
    fees = models.DecimalField("رسوم مخصومة", max_digits=14, decimal_places=2, default=0)
    box = models.ForeignKey("treasury.CashBox", on_delete=models.PROTECT, related_name="+", verbose_name="دخل في")
    entry = models.ForeignKey("ledger.JournalEntry", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    note = models.CharField("بيان", max_length=200, blank=True)
    by = models.CharField("سجّلها", max_length=100, blank=True)
    cancelled = models.BooleanField("ملغاة", default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]


class OnlineOrder(models.Model):
    store = models.ForeignKey(Store, null=True, blank=True, on_delete=models.PROTECT, related_name="orders")  # none = a manual order
    ext_id = models.CharField(max_length=120)
    number = models.CharField("رقم الطلب", max_length=60)
    status = models.CharField("الحالة", max_length=10, choices=STATUSES, default="new", db_index=True)
    ext_status = models.CharField("الحالة على المنصة", max_length=40, blank=True)
    pay = models.CharField("الدفع", max_length=8, choices=[("cod", "الدفع عند الاستلام"), ("prepaid", "مدفوع أونلاين")], default="cod")
    customer = models.CharField("العميل", max_length=150, blank=True)
    phone = models.CharField("الهاتف", max_length=40, blank=True)
    city = models.CharField("المحافظة / المدينة", max_length=100, blank=True)
    district = models.CharField("المنطقة", max_length=100, blank=True)
    address = models.CharField("العنوان", max_length=400, blank=True)
    note = models.CharField("ملاحظات", max_length=400, blank=True)
    subtotal = models.DecimalField("الأصناف", max_digits=14, decimal_places=2, default=0)
    shipping = models.DecimalField("الشحن", max_digits=14, decimal_places=2, default=0)
    discount = models.DecimalField("الخصم", max_digits=14, decimal_places=2, default=0)
    total = models.DecimalField("الإجمالي", max_digits=14, decimal_places=2, default=0)
    placed_at = models.DateTimeField("وقت الطلب")
    imported_at = models.DateTimeField(auto_now_add=True)
    branch = models.ForeignKey("pos.Branch", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    reserved = models.BooleanField("محجوز من المخزون", default=False)
    carrier = models.ForeignKey(Carrier, null=True, blank=True, on_delete=models.PROTECT, related_name="orders", verbose_name="شركة الشحن")
    awb = models.CharField("رقم البوليصة", max_length=60, blank=True, db_index=True)
    ship_ref = models.CharField(max_length=80, blank=True)  # the carrier's own id of the shipment
    track = models.CharField("آخر حالة عند شركة الشحن", max_length=200, blank=True)
    track_at = models.DateTimeField(null=True, blank=True)
    payer = models.ForeignKey("ledger.Partner", null=True, blank=True, on_delete=models.PROTECT, related_name="+", verbose_name="المبلغ مستحق على")
    cod_collected = models.BooleanField("حُصِّل من العميل", default=False)
    settlement = models.ForeignKey(Settlement, null=True, blank=True, on_delete=models.SET_NULL, related_name="orders")
    sale_entry = models.ForeignKey("ledger.JournalEntry", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    sale_move = models.ForeignKey("inventory.StockMove", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    return_entry = models.ForeignKey("ledger.JournalEntry", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    return_move = models.ForeignKey("inventory.StockMove", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    shipped_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    outbox = models.JSONField(default=list, blank=True)  # statuses still to send to the platform (sent when it answers)
    flags = models.CharField("تنبيهات", max_length=400, blank=True)
    raw = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = [("store", "ext_id")]
        ordering = ["-placed_at", "-id"]
        verbose_name = "طلب أونلاين"
        verbose_name_plural = "الطلبات الأونلاين"

    def __str__(self):
        return self.number


class OnlineOrderLine(models.Model):
    order = models.ForeignKey(OnlineOrder, on_delete=models.CASCADE, related_name="lines")
    item = models.ForeignKey("inventory.Item", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    variant_id = models.CharField(max_length=120, blank=True)
    sku = models.CharField(max_length=120, blank=True)
    title = models.CharField(max_length=300, blank=True)
    qty = models.DecimalField(max_digits=12, decimal_places=3)
    price = models.DecimalField(max_digits=14, decimal_places=2)
    total = models.DecimalField(max_digits=14, decimal_places=2)
    cost = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)  # unit cost when it left the store

    class Meta:
        ordering = ["id"]


class SyncLog(models.Model):
    at = models.DateTimeField(auto_now_add=True, db_index=True)
    store = models.ForeignKey(Store, null=True, blank=True, on_delete=models.CASCADE, related_name="logs")
    carrier = models.ForeignKey(Carrier, null=True, blank=True, on_delete=models.CASCADE, related_name="logs")
    order = models.ForeignKey(OnlineOrder, null=True, blank=True, on_delete=models.SET_NULL, related_name="logs")
    level = models.CharField(max_length=5, default="ok")  # ok / warn / error
    kind = models.CharField(max_length=10)  # connect / stock / price / orders / status / ship / track / import
    message = models.CharField(max_length=400)

    class Meta:
        ordering = ["-at", "-id"]

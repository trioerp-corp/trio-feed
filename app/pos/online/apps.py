from django.apps import AppConfig


class OnlineConfig(AppConfig):
    """1.27 — the business's own online store (Shopify / WooCommerce / EasyOrders) and the shipping companies (Bosta / Mylerz /
    Aramex), run from inside the program. Inside «pos» so every updater carries it (acc_apply_update.ALLOWED_TOP)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "pos.online"
    label = "online"
    verbose_name = "المتجر الإلكتروني وشركات الشحن"

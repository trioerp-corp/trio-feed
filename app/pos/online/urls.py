from django.urls import path

from . import views

urlpatterns = [
    path("ui/online/", views.board, name="online_board"),
    path("ui/online/new/", views.manual_order, name="online_new"),
    path("ui/online/order/<int:pk>/", views.order_page, name="online_order"),
    path("ui/online/order/<int:pk>/label/", views.order_label, name="online_label"),
    path("ui/online/order/<int:pk>/<str:kind>/", views.order_print, name="online_print"),
    path("ui/online/stores/", views.stores, name="online_stores"),
    path("ui/online/stores/<int:pk>/", views.store_page, name="online_store"),
    path("ui/online/items/", views.items, name="online_items"),
    path("ui/online/log/", views.log_page, name="online_log"),
    path("ui/online/report/", views.report, name="online_report"),
    path("ui/shipping/", views.carriers_page, name="shipping"),
    path("ui/shipping/settle/", views.settle_page, name="shipping_settle"),
]

from django.urls import path

from .views import (
    AdminOrderDetailView,
    AdminOrderListView,
    AdminOrderRefundView,
    AdminOrderStatusUpdateView,
)

urlpatterns = [
    path('orders/', AdminOrderListView.as_view(), name='admin_order_list'),
    path('orders/<uuid:pk>/', AdminOrderDetailView.as_view(), name='admin_order_detail'),
    path('orders/<uuid:pk>/status/', AdminOrderStatusUpdateView.as_view(), name='admin_order_status'),
    path('orders/<uuid:pk>/refund/', AdminOrderRefundView.as_view(), name='admin_order_refund'),
]

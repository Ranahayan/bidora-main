from django.urls import path

from .views import (
    OrderCancelView,
    OrderDetailView,
    OrderListCreateView,
    OrderPayView,
)

urlpatterns = [
    path('', OrderListCreateView.as_view(), name='order_list'),
    path('<uuid:pk>/', OrderDetailView.as_view(), name='order_detail'),
    path('<uuid:pk>/pay/', OrderPayView.as_view(), name='order_pay'),
    path('<uuid:pk>/cancel/', OrderCancelView.as_view(), name='order_cancel'),
]

from django.urls import path

from .views import (
    AdminPaymentListView,
    AdminPaymentDetailView,
    AdminRefundView,
    AdminGatewayConfigView,
)

app_name = 'payments_admin'

urlpatterns = [
    path('payments/', AdminPaymentListView.as_view(), name='payment_list'),
    path('payments/<uuid:payment_id>/', AdminPaymentDetailView.as_view(), name='payment_detail'),
    path('refund/', AdminRefundView.as_view(), name='refund'),
    path('gateways/', AdminGatewayConfigView.as_view(), name='gateway_configs'),
]

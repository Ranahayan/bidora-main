from django.urls import path

from .views import (
    AvailableGatewaysView,
    InitiatePaymentView,
    ConfirmPaymentView,
    PaymentStatusView,
    PaymentWebhookView,
    UserPaymentsView,
)

app_name = 'payments'

urlpatterns = [
    # Gateway info
    path('gateways/', AvailableGatewaysView.as_view(), name='available_gateways'),

    # Payment operations
    path('initiate/', InitiatePaymentView.as_view(), name='initiate_payment'),
    path('<uuid:payment_id>/confirm/', ConfirmPaymentView.as_view(), name='confirm_payment'),
    path('<uuid:payment_id>/status/', PaymentStatusView.as_view(), name='payment_status'),

    # User payments
    path('my-payments/', UserPaymentsView.as_view(), name='user_payments'),

    # Webhooks (unauthenticated)
    path('webhook/<str:gateway_type>/', PaymentWebhookView.as_view(), name='webhook'),
]

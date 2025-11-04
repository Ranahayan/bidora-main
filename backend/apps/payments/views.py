from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order
from core.permissions import IsAdmin
from .models import Payment, PaymentGatewayConfig
from .serializers import (
    InitiatePaymentSerializer,
    PaymentSerializer,
    PaymentDetailSerializer,
    RefundRequestSerializer,
    PaymentGatewayConfigSerializer,
)
from .services import PaymentService
from .gateways import PaymentGatewayFactory


class AvailableGatewaysView(APIView):
    """List available payment gateways."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get list of active payment gateways."""
        gateways = PaymentService.get_available_gateways()
        return Response(gateways)


class InitiatePaymentView(APIView):
    """Create a payment intent for an order."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Initiate payment for an order.

        Request body:
            - order_id: UUID of the order
            - gateway: (optional) Gateway name to use
            - currency: (optional) Currency code, default USD

        Returns:
            - payment_id: Internal payment ID
            - gateway_payment_id: Gateway's payment ID
            - client_secret: Secret for frontend confirmation
            - status: Payment status
        """
        serializer = InitiatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order = get_object_or_404(
            Order,
            id=serializer.validated_data['order_id'],
            user=request.user
        )

        # Check order is payable
        if order.payment_status != Order.PaymentStatus.PENDING:
            return Response(
                {'detail': 'Order is not pending payment.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if order.is_payment_overdue:
            return Response(
                {'detail': 'Payment deadline has expired.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            payment, result = PaymentService.initiate_payment(
                order=order,
                gateway_name=serializer.validated_data.get('gateway'),
                currency=serializer.validated_data.get('currency', 'USD')
            )

            if result.success:
                return Response({
                    'payment_id': str(payment.id),
                    'gateway_payment_id': result.payment_id,
                    'client_secret': result.client_secret,
                    'redirect_url': result.redirect_url,
                    'status': result.status,
                    'amount': str(payment.amount),
                    'currency': payment.currency,
                })
            else:
                return Response(
                    {'detail': result.error_message or 'Payment initiation failed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except ValueError as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class ConfirmPaymentView(APIView):
    """Confirm a payment after frontend completion."""

    permission_classes = [IsAuthenticated]

    def post(self, request, payment_id):
        """
        Confirm payment status with gateway.

        This endpoint is called after the frontend completes payment
        to verify the payment status with the gateway.
        """
        payment = get_object_or_404(
            Payment,
            id=payment_id,
            order__user=request.user
        )

        result = PaymentService.confirm_payment(payment)

        return Response({
            'success': result.success,
            'status': payment.status,
            'order_payment_status': payment.order.payment_status,
            'order_delivery_status': payment.order.delivery_status,
            'error_message': result.error_message,
        })


class PaymentStatusView(APIView):
    """Check payment status."""

    permission_classes = [IsAuthenticated]

    def get(self, request, payment_id):
        """Get current payment status."""
        payment = get_object_or_404(
            Payment,
            id=payment_id,
            order__user=request.user
        )

        # Check with gateway for latest status
        gateway_status = PaymentService.check_payment_status(payment)

        return Response({
            'payment_id': str(payment.id),
            'status': payment.status,
            'gateway_status': gateway_status,
            'amount': str(payment.amount),
            'currency': payment.currency,
            'paid_at': payment.paid_at,
        })


class PaymentWebhookView(APIView):
    """Handle webhooks from payment gateways."""

    permission_classes = [AllowAny]  # Webhooks are unauthenticated

    def post(self, request, gateway_type):
        """
        Process webhook from payment gateway.

        The gateway_type is used to route to the correct handler.
        Each gateway has its own signature verification.
        """
        try:
            config = PaymentGatewayConfig.objects.filter(
                gateway_type=gateway_type,
                is_active=True
            ).first()

            if not config:
                return Response(
                    {'detail': f'Gateway {gateway_type} not configured'},
                    status=status.HTTP_404_NOT_FOUND
                )

            gateway = PaymentGatewayFactory.get_gateway(config)

            # Get signature header (varies by gateway)
            signature = request.headers.get('Stripe-Signature', '')

            # Parse and verify webhook
            event_data = gateway.handle_webhook(request.body, signature)

            # Process the event
            PaymentService.handle_webhook_event(gateway_type, event_data)

            return Response({'received': True})

        except ValueError as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserPaymentsView(APIView):
    """List user's payments."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get all payments for current user."""
        payments = Payment.objects.filter(
            order__user=request.user
        ).select_related('gateway_config', 'order').order_by('-created_at')

        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


# Admin Views

class AdminPaymentListView(APIView):
    """Admin: List all payments."""

    permission_classes = [IsAdmin]

    def get(self, request):
        """Get all payments with filtering."""
        payments = Payment.objects.all().select_related(
            'gateway_config', 'order', 'order__user'
        ).order_by('-created_at')

        # Optional filtering
        status_filter = request.query_params.get('status')
        if status_filter:
            payments = payments.filter(status=status_filter)

        gateway_filter = request.query_params.get('gateway')
        if gateway_filter:
            payments = payments.filter(gateway_config__name=gateway_filter)

        serializer = PaymentDetailSerializer(payments[:100], many=True)
        return Response(serializer.data)


class AdminPaymentDetailView(APIView):
    """Admin: Get payment details."""

    permission_classes = [IsAdmin]

    def get(self, request, payment_id):
        """Get detailed payment information."""
        payment = get_object_or_404(Payment, id=payment_id)
        serializer = PaymentDetailSerializer(payment)
        return Response(serializer.data)


class AdminRefundView(APIView):
    """Admin: Process refund."""

    permission_classes = [IsAdmin]

    def post(self, request):
        """
        Process a refund for a payment.

        Request body:
            - payment_id: UUID of the payment
            - amount: Amount to refund
            - reason: (optional) Reason for refund
        """
        serializer = RefundRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payment = get_object_or_404(
            Payment,
            id=serializer.validated_data['payment_id']
        )

        refund, result = PaymentService.process_refund(
            payment=payment,
            amount=serializer.validated_data['amount'],
            reason=serializer.validated_data.get('reason', ''),
            processed_by=request.user
        )

        if result.success:
            return Response({
                'success': True,
                'refund_id': str(refund.id) if refund else None,
                'status': refund.status if refund else 'failed',
                'payment_status': payment.status,
            })
        else:
            return Response(
                {'detail': result.error_message or 'Refund failed'},
                status=status.HTTP_400_BAD_REQUEST
            )


class AdminGatewayConfigView(APIView):
    """Admin: Manage gateway configurations."""

    permission_classes = [IsAdmin]

    def get(self, request):
        """List all gateway configurations."""
        configs = PaymentGatewayConfig.objects.all()
        serializer = PaymentGatewayConfigSerializer(configs, many=True)
        return Response(serializer.data)

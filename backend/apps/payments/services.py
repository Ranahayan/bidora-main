from decimal import Decimal
from typing import Optional
from django.utils import timezone
from django.db import transaction

from apps.orders.models import Order
from .models import Payment, Refund, PaymentGatewayConfig, PaymentStatus, RefundStatus
from .gateways import PaymentGatewayFactory, PaymentResult, RefundResult


class PaymentService:
    """
    Service for orchestrating payment operations.

    This is the main interface for processing payments. It handles:
    - Gateway selection
    - Payment creation and tracking
    - Webhook processing
    - Refunds
    """

    @staticmethod
    def get_gateway_config(gateway_name: Optional[str] = None) -> PaymentGatewayConfig:
        """
        Get gateway configuration by name or default.

        Args:
            gateway_name: Optional specific gateway name

        Returns:
            PaymentGatewayConfig instance
        """
        if gateway_name:
            config = PaymentGatewayConfig.objects.filter(
                name=gateway_name,
                is_active=True
            ).first()
            if not config:
                raise ValueError(f"Gateway '{gateway_name}' not found or inactive")
            return config

        config = PaymentGatewayConfig.objects.filter(
            is_active=True,
            is_default=True
        ).first()

        if not config:
            # Fall back to any active gateway
            config = PaymentGatewayConfig.objects.filter(is_active=True).first()

        if not config:
            raise ValueError("No payment gateway configured")

        return config

    @staticmethod
    @transaction.atomic
    def initiate_payment(
        order: Order,
        gateway_name: Optional[str] = None,
        currency: str = 'USD'
    ) -> tuple[Payment, PaymentResult]:
        """
        Start payment process for an order.

        Args:
            order: Order to pay for
            gateway_name: Optional specific gateway to use
            currency: Payment currency

        Returns:
            Tuple of (Payment record, PaymentResult from gateway)
        """
        config = PaymentService.get_gateway_config(gateway_name)
        gateway = PaymentGatewayFactory.get_gateway(config)

        # Create payment intent with gateway
        result = gateway.create_payment_intent(
            amount=order.total,
            currency=currency,
            order_id=str(order.id),
            metadata={
                'order_number': order.order_number,
                'user_id': str(order.user.id),
            }
        )

        # Create payment record
        payment = Payment.objects.create(
            order=order,
            gateway_config=config,
            amount=order.total,
            currency=currency,
            status=PaymentStatus.PENDING if result.success else PaymentStatus.FAILED,
            gateway_payment_id=result.payment_id or '',
            client_secret=result.client_secret or '',
            gateway_response=result.raw_response,
            error_message=result.error_message or '',
        )

        return payment, result

    @staticmethod
    @transaction.atomic
    def confirm_payment(payment: Payment) -> PaymentResult:
        """
        Confirm a payment with the gateway and update status.

        Args:
            payment: Payment to confirm

        Returns:
            PaymentResult from gateway
        """
        gateway = PaymentGatewayFactory.get_gateway(payment.gateway_config)
        result = gateway.confirm_payment(payment.gateway_payment_id)

        # Update payment status
        if result.success:
            payment.status = PaymentStatus.COMPLETED
            payment.paid_at = timezone.now()

            # Update order payment status
            payment.order.payment_status = Order.PaymentStatus.PAID
            payment.order.save()
        else:
            payment.status = PaymentStatus.FAILED
            payment.error_message = result.error_message or ''

        payment.gateway_response = result.raw_response
        payment.save()

        return result

    @staticmethod
    def check_payment_status(payment: Payment) -> str:
        """
        Check current payment status with gateway.

        Args:
            payment: Payment to check

        Returns:
            Status string from gateway
        """
        gateway = PaymentGatewayFactory.get_gateway(payment.gateway_config)
        return gateway.get_payment_status(payment.gateway_payment_id)

    @staticmethod
    @transaction.atomic
    def process_refund(
        payment: Payment,
        amount: Decimal,
        reason: str = '',
        processed_by=None
    ) -> tuple[Optional[Refund], RefundResult]:
        """
        Process a refund for a payment.

        Args:
            payment: Payment to refund
            amount: Amount to refund
            reason: Reason for refund
            processed_by: User processing the refund

        Returns:
            Tuple of (Refund record, RefundResult from gateway)
        """
        if not payment.can_refund:
            return None, RefundResult(
                success=False,
                status='failed',
                error_message='Payment cannot be refunded'
            )

        if amount > payment.refundable_amount:
            return None, RefundResult(
                success=False,
                status='failed',
                error_message=f'Refund amount exceeds refundable amount (${payment.refundable_amount})'
            )

        gateway = PaymentGatewayFactory.get_gateway(payment.gateway_config)
        result = gateway.refund_payment(
            payment.gateway_payment_id,
            amount,
            reason or 'requested_by_customer'
        )

        if result.success:
            refund = Refund.objects.create(
                payment=payment,
                amount=amount,
                reason=reason,
                status=RefundStatus.COMPLETED,
                gateway_refund_id=result.refund_id or '',
                gateway_response=result.raw_response,
                processed_at=timezone.now(),
                processed_by=processed_by,
            )

            # Update payment status
            if amount >= payment.refundable_amount:
                payment.status = PaymentStatus.REFUNDED
            else:
                payment.status = PaymentStatus.PARTIALLY_REFUNDED
            payment.save()

            # Update order payment status if fully refunded
            if payment.status == PaymentStatus.REFUNDED:
                payment.order.payment_status = Order.PaymentStatus.REFUNDED
                payment.order.save()

            return refund, result
        else:
            # Create failed refund record for tracking
            refund = Refund.objects.create(
                payment=payment,
                amount=amount,
                reason=reason,
                status=RefundStatus.FAILED,
                gateway_response=result.raw_response,
                processed_by=processed_by,
            )
            return refund, result

    @staticmethod
    @transaction.atomic
    def handle_webhook_event(gateway_type: str, event_data: dict) -> None:
        """
        Process a webhook event from a payment gateway.

        Args:
            gateway_type: Type of gateway (e.g., 'stripe')
            event_data: Parsed event data from gateway
        """
        event_type = event_data.get('event_type', '')
        payment_id = event_data.get('payment_id')

        if not payment_id:
            return

        payment = Payment.objects.filter(
            gateway_payment_id=payment_id
        ).first()

        if not payment:
            return

        # Handle different event types
        if 'succeeded' in event_type or event_data.get('status') == 'succeeded':
            if payment.status != PaymentStatus.COMPLETED:
                payment.status = PaymentStatus.COMPLETED
                payment.paid_at = timezone.now()
                payment.gateway_response = event_data.get('data', {})
                payment.save()

                payment.order.payment_status = Order.PaymentStatus.PAID
                payment.order.save()

        elif 'failed' in event_type or 'canceled' in event_type:
            payment.status = PaymentStatus.FAILED
            payment.error_message = event_data.get('error_message', 'Payment failed')
            payment.gateway_response = event_data.get('data', {})
            payment.save()

        elif 'requires_action' in event_type:
            payment.status = PaymentStatus.REQUIRES_ACTION
            payment.gateway_response = event_data.get('data', {})
            payment.save()

    @staticmethod
    def get_available_gateways() -> list[dict]:
        """
        Get list of available payment gateways for frontend.

        Returns:
            List of gateway info dicts
        """
        configs = PaymentGatewayConfig.objects.filter(is_active=True)
        return [
            {
                'name': config.name,
                'display_name': config.display_name,
                'gateway_type': config.gateway_type,
                'is_default': config.is_default,
            }
            for config in configs
        ]

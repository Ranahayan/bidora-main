import stripe
from decimal import Decimal
from typing import Optional

from .base import BasePaymentGateway, PaymentResult, RefundResult


class StripeGateway(BasePaymentGateway):
    """
    Stripe payment gateway implementation.

    Required credentials:
        - secret_key: Stripe secret key (sk_test_... or sk_live_...)
        - public_key: Stripe publishable key (pk_test_... or pk_live_...)
        - webhook_secret: Webhook signing secret (whsec_...)

    Optional settings:
        - capture_method: 'automatic' or 'manual'
        - statement_descriptor: Descriptor on bank statement
    """

    def __init__(self, config):
        super().__init__(config)
        stripe.api_key = self.credentials.get('secret_key')

    def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        order_id: str,
        metadata: Optional[dict] = None
    ) -> PaymentResult:
        """Create a Stripe PaymentIntent."""
        try:
            intent_params = {
                'amount': int(amount * 100),  # Stripe uses cents
                'currency': currency.lower(),
                'metadata': {
                    'order_id': order_id,
                    **(metadata or {})
                },
                'automatic_payment_methods': {'enabled': True},
            }

            # Add optional settings
            if self.settings.get('capture_method'):
                intent_params['capture_method'] = self.settings['capture_method']
            if self.settings.get('statement_descriptor'):
                intent_params['statement_descriptor'] = self.settings['statement_descriptor']

            intent = stripe.PaymentIntent.create(**intent_params)

            return PaymentResult(
                success=True,
                payment_id=intent.id,
                status=intent.status,
                client_secret=intent.client_secret,
                raw_response=intent.to_dict() if hasattr(intent, 'to_dict') else dict(intent)
            )

        except stripe.error.CardError as e:
            return PaymentResult(
                success=False,
                status='failed',
                error_message=f"Card error: {e.user_message}"
            )
        except stripe.error.StripeError as e:
            return PaymentResult(
                success=False,
                status='failed',
                error_message=str(e)
            )

    def confirm_payment(self, payment_id: str) -> PaymentResult:
        """Check payment status and confirm if needed."""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_id)

            return PaymentResult(
                success=intent.status == 'succeeded',
                payment_id=intent.id,
                status=intent.status,
                raw_response=intent.to_dict() if hasattr(intent, 'to_dict') else dict(intent)
            )

        except stripe.error.StripeError as e:
            return PaymentResult(
                success=False,
                status='failed',
                error_message=str(e)
            )

    def refund_payment(
        self,
        payment_id: str,
        amount: Decimal,
        reason: Optional[str] = None
    ) -> RefundResult:
        """Create a refund for a payment."""
        try:
            refund_params = {
                'payment_intent': payment_id,
                'amount': int(amount * 100),
            }

            # Map reason to Stripe's allowed values
            if reason:
                reason_map = {
                    'duplicate': 'duplicate',
                    'fraudulent': 'fraudulent',
                    'requested_by_customer': 'requested_by_customer',
                }
                refund_params['reason'] = reason_map.get(reason, 'requested_by_customer')

            refund = stripe.Refund.create(**refund_params)

            return RefundResult(
                success=refund.status in ['succeeded', 'pending'],
                refund_id=refund.id,
                status=refund.status,
                raw_response=refund.to_dict() if hasattr(refund, 'to_dict') else dict(refund)
            )

        except stripe.error.StripeError as e:
            return RefundResult(
                success=False,
                status='failed',
                error_message=str(e)
            )

    def get_payment_status(self, payment_id: str) -> str:
        """Get current payment status from Stripe."""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_id)
            return intent.status
        except stripe.error.StripeError:
            return 'unknown'

    def handle_webhook(self, payload: bytes, signature: str) -> dict:
        """
        Process Stripe webhook event.

        Args:
            payload: Raw request body
            signature: Stripe-Signature header value

        Returns:
            Parsed event data with event_type and relevant data
        """
        webhook_secret = self.credentials.get('webhook_secret')

        try:
            event = stripe.Webhook.construct_event(
                payload, signature, webhook_secret
            )

            # Extract relevant data based on event type
            event_data = {
                'event_type': event.type,
                'event_id': event.id,
                'data': event.data.object.to_dict() if hasattr(event.data.object, 'to_dict') else dict(event.data.object),
            }

            # Add payment-specific fields
            if event.type.startswith('payment_intent'):
                event_data['payment_id'] = event.data.object.id
                event_data['order_id'] = event.data.object.metadata.get('order_id')
                event_data['status'] = event.data.object.status

            return event_data

        except stripe.error.SignatureVerificationError:
            raise ValueError("Invalid webhook signature")
        except Exception as e:
            raise ValueError(f"Webhook processing error: {str(e)}")

    def capture_payment(self, payment_id: str) -> PaymentResult:
        """
        Capture a previously authorized payment.
        Only needed if capture_method is 'manual'.
        """
        try:
            intent = stripe.PaymentIntent.capture(payment_id)

            return PaymentResult(
                success=intent.status == 'succeeded',
                payment_id=intent.id,
                status=intent.status,
                raw_response=intent.to_dict() if hasattr(intent, 'to_dict') else dict(intent)
            )

        except stripe.error.StripeError as e:
            return PaymentResult(
                success=False,
                status='failed',
                error_message=str(e)
            )

    def cancel_payment(self, payment_id: str) -> PaymentResult:
        """Cancel a payment intent that hasn't been captured."""
        try:
            intent = stripe.PaymentIntent.cancel(payment_id)

            return PaymentResult(
                success=intent.status == 'canceled',
                payment_id=intent.id,
                status=intent.status,
                raw_response=intent.to_dict() if hasattr(intent, 'to_dict') else dict(intent)
            )

        except stripe.error.StripeError as e:
            return PaymentResult(
                success=False,
                status='failed',
                error_message=str(e)
            )

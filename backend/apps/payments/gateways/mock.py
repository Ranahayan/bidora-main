import uuid
from decimal import Decimal
from typing import Optional

from .base import BasePaymentGateway, PaymentResult, RefundResult


class MockGateway(BasePaymentGateway):
    """
    Mock payment gateway for testing.

    Settings:
        - should_fail: If True, all payments will fail
        - fail_message: Custom error message when failing
        - delay_seconds: Simulated processing delay

    This gateway always succeeds (unless configured to fail) and generates
    fake payment/refund IDs for testing purposes.
    """

    def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        order_id: str,
        metadata: Optional[dict] = None
    ) -> PaymentResult:
        """Create a mock payment intent."""
        if self.settings.get('should_fail'):
            return PaymentResult(
                success=False,
                status='failed',
                error_message=self.settings.get('fail_message', 'Mock payment failed')
            )

        payment_id = f"mock_pi_{uuid.uuid4().hex[:16]}"
        client_secret = f"{payment_id}_secret_{uuid.uuid4().hex[:8]}"

        return PaymentResult(
            success=True,
            payment_id=payment_id,
            status='requires_payment_method',
            client_secret=client_secret,
            raw_response={
                'id': payment_id,
                'amount': int(amount * 100),
                'currency': currency.lower(),
                'status': 'requires_payment_method',
                'metadata': {
                    'order_id': order_id,
                    **(metadata or {})
                }
            }
        )

    def confirm_payment(self, payment_id: str) -> PaymentResult:
        """Confirm a mock payment (always succeeds)."""
        if self.settings.get('should_fail'):
            return PaymentResult(
                success=False,
                payment_id=payment_id,
                status='failed',
                error_message=self.settings.get('fail_message', 'Mock payment confirmation failed')
            )

        return PaymentResult(
            success=True,
            payment_id=payment_id,
            status='succeeded',
            raw_response={
                'id': payment_id,
                'status': 'succeeded'
            }
        )

    def refund_payment(
        self,
        payment_id: str,
        amount: Decimal,
        reason: Optional[str] = None
    ) -> RefundResult:
        """Create a mock refund."""
        if self.settings.get('should_fail'):
            return RefundResult(
                success=False,
                status='failed',
                error_message=self.settings.get('fail_message', 'Mock refund failed')
            )

        refund_id = f"mock_re_{uuid.uuid4().hex[:16]}"

        return RefundResult(
            success=True,
            refund_id=refund_id,
            status='succeeded',
            raw_response={
                'id': refund_id,
                'payment_intent': payment_id,
                'amount': int(amount * 100),
                'status': 'succeeded',
                'reason': reason
            }
        )

    def get_payment_status(self, payment_id: str) -> str:
        """Get mock payment status."""
        # In a real scenario, you'd track this in memory or a test database
        return 'succeeded'

    def handle_webhook(self, payload: bytes, signature: str) -> dict:
        """Process mock webhook."""
        import json
        try:
            data = json.loads(payload)
            return {
                'event_type': data.get('type', 'payment_intent.succeeded'),
                'event_id': f"mock_evt_{uuid.uuid4().hex[:16]}",
                'data': data.get('data', {}),
                'payment_id': data.get('data', {}).get('id'),
                'status': data.get('data', {}).get('status', 'succeeded')
            }
        except json.JSONDecodeError:
            raise ValueError("Invalid webhook payload")

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Optional


@dataclass
class PaymentResult:
    """Result from payment gateway operations."""
    success: bool
    payment_id: Optional[str] = None
    status: str = ''
    client_secret: Optional[str] = None  # For client-side confirmation (Stripe)
    redirect_url: Optional[str] = None   # For 3D Secure, redirects
    error_message: Optional[str] = None
    raw_response: dict = field(default_factory=dict)


@dataclass
class RefundResult:
    """Result from refund operations."""
    success: bool
    refund_id: Optional[str] = None
    status: str = ''
    error_message: Optional[str] = None
    raw_response: dict = field(default_factory=dict)


class BasePaymentGateway(ABC):
    """
    Abstract base class for all payment gateways.

    To add a new gateway:
    1. Create a new file in gateways/ (e.g., unionpay.py)
    2. Implement this interface
    3. Register in factory.py GATEWAY_REGISTRY
    """

    def __init__(self, config):
        """
        Initialize gateway with configuration.

        Args:
            config: PaymentGatewayConfig model instance
        """
        self.config = config
        self.credentials = config.credentials
        self.settings = config.settings

    @abstractmethod
    def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        order_id: str,
        metadata: Optional[dict] = None
    ) -> PaymentResult:
        """
        Create a payment intent/session.

        Args:
            amount: Payment amount
            currency: ISO currency code (e.g., 'USD')
            order_id: Internal order ID
            metadata: Additional data to store with payment

        Returns:
            PaymentResult with client_secret for frontend confirmation
        """
        pass

    @abstractmethod
    def confirm_payment(self, payment_id: str) -> PaymentResult:
        """
        Confirm/capture a payment.

        Args:
            payment_id: Gateway's payment identifier

        Returns:
            PaymentResult with updated status
        """
        pass

    @abstractmethod
    def refund_payment(
        self,
        payment_id: str,
        amount: Decimal,
        reason: Optional[str] = None
    ) -> RefundResult:
        """
        Refund a payment (full or partial).

        Args:
            payment_id: Gateway's payment identifier
            amount: Amount to refund
            reason: Reason for refund

        Returns:
            RefundResult with refund status
        """
        pass

    @abstractmethod
    def get_payment_status(self, payment_id: str) -> str:
        """
        Check current payment status.

        Args:
            payment_id: Gateway's payment identifier

        Returns:
            Status string (gateway-specific)
        """
        pass

    @abstractmethod
    def handle_webhook(self, payload: bytes, signature: str) -> dict:
        """
        Process webhook from gateway.

        Args:
            payload: Raw request body
            signature: Signature header for verification

        Returns:
            Parsed event data
        """
        pass

    def get_public_key(self) -> Optional[str]:
        """Get public/publishable key for frontend."""
        return self.credentials.get('public_key') or self.credentials.get('publishable_key')

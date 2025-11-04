from django.db import models

from core.models import BaseModel


class GatewayType(models.TextChoices):
    """Supported payment gateway types."""
    STRIPE = 'stripe', 'Stripe'
    MOCK = 'mock', 'Mock (Testing)'
    # Add new gateways here:
    # UNIONPAY = 'unionpay', 'UnionPay'
    # VISA_DIRECT = 'visa_direct', 'Visa Direct'
    # PAYPAL = 'paypal', 'PayPal'


class PaymentStatus(models.TextChoices):
    """Payment status choices."""
    PENDING = 'pending', 'Pending'
    PROCESSING = 'processing', 'Processing'
    REQUIRES_ACTION = 'requires_action', 'Requires Action'
    COMPLETED = 'completed', 'Completed'
    FAILED = 'failed', 'Failed'
    CANCELLED = 'cancelled', 'Cancelled'
    REFUNDED = 'refunded', 'Refunded'
    PARTIALLY_REFUNDED = 'partially_refunded', 'Partially Refunded'


class RefundStatus(models.TextChoices):
    """Refund status choices."""
    PENDING = 'pending', 'Pending'
    PROCESSING = 'processing', 'Processing'
    COMPLETED = 'completed', 'Completed'
    FAILED = 'failed', 'Failed'


class PaymentGatewayConfig(BaseModel):
    """
    Store gateway credentials and settings.

    This allows configuring multiple gateways and switching between them
    based on region, currency, or customer preference.
    """
    name = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique identifier (e.g., 'stripe_us', 'unionpay_cn')"
    )
    display_name = models.CharField(
        max_length=100,
        help_text="Display name for customers"
    )
    gateway_type = models.CharField(
        max_length=20,
        choices=GatewayType.choices,
        help_text="Payment gateway provider"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this gateway is available for use"
    )
    is_default = models.BooleanField(
        default=False,
        help_text="Use as default when no gateway specified"
    )
    credentials = models.JSONField(
        default=dict,
        help_text="API keys and secrets (stored encrypted in production)"
    )
    settings = models.JSONField(
        default=dict,
        help_text="Gateway-specific settings"
    )
    supported_currencies = models.JSONField(
        default=list,
        blank=True,
        help_text="ISO currency codes this gateway supports (e.g., ['USD', 'EUR'])"
    )
    supported_countries = models.JSONField(
        default=list,
        blank=True,
        help_text="ISO country codes this gateway supports (e.g., ['US', 'CA'])"
    )
    priority = models.PositiveIntegerField(
        default=0,
        help_text="Priority for gateway selection (higher = preferred)"
    )

    class Meta:
        ordering = ['-priority', 'name']
        verbose_name = 'Payment Gateway Config'
        verbose_name_plural = 'Payment Gateway Configs'

    def __str__(self):
        status = 'Active' if self.is_active else 'Inactive'
        default = ' (Default)' if self.is_default else ''
        return f"{self.display_name} [{self.gateway_type}] - {status}{default}"

    def save(self, *args, **kwargs):
        # Ensure only one default gateway
        if self.is_default:
            PaymentGatewayConfig.objects.filter(
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class Payment(BaseModel):
    """
    Track all payment attempts and their status.

    Each order can have multiple payment attempts (e.g., if first attempt fails).
    """
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.PROTECT,
        related_name='payments'
    )
    gateway_config = models.ForeignKey(
        PaymentGatewayConfig,
        on_delete=models.PROTECT,
        related_name='payments'
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    currency = models.CharField(
        max_length=3,
        default='USD'
    )
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )
    gateway_payment_id = models.CharField(
        max_length=255,
        blank=True,
        help_text="External payment ID from gateway (e.g., Stripe PaymentIntent ID)"
    )
    gateway_response = models.JSONField(
        default=dict,
        help_text="Full response from gateway for debugging"
    )
    client_secret = models.CharField(
        max_length=255,
        blank=True,
        help_text="Client secret for frontend confirmation"
    )
    error_message = models.TextField(
        blank=True,
        help_text="Error message if payment failed"
    )
    metadata = models.JSONField(
        default=dict,
        help_text="Additional metadata"
    )
    paid_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When payment was confirmed"
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'

    def __str__(self):
        return f"Payment {self.id} - {self.order.order_number} - {self.status}"

    @property
    def is_successful(self) -> bool:
        return self.status == PaymentStatus.COMPLETED

    @property
    def can_refund(self) -> bool:
        return self.status in [
            PaymentStatus.COMPLETED,
            PaymentStatus.PARTIALLY_REFUNDED
        ]

    @property
    def refunded_amount(self) -> 'Decimal':
        return sum(r.amount for r in self.refunds.filter(status=RefundStatus.COMPLETED))

    @property
    def refundable_amount(self) -> 'Decimal':
        return self.amount - self.refunded_amount


class Refund(BaseModel):
    """
    Track refunds separately for auditing.

    Supports partial refunds - an order can have multiple refunds.
    """
    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name='refunds'
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    reason = models.TextField(
        blank=True,
        help_text="Reason for refund"
    )
    status = models.CharField(
        max_length=20,
        choices=RefundStatus.choices,
        default=RefundStatus.PENDING
    )
    gateway_refund_id = models.CharField(
        max_length=255,
        blank=True,
        help_text="External refund ID from gateway"
    )
    gateway_response = models.JSONField(
        default=dict,
        help_text="Full response from gateway"
    )
    processed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When refund was processed"
    )
    processed_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_refunds'
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Refund'
        verbose_name_plural = 'Refunds'

    def __str__(self):
        return f"Refund {self.id} - ${self.amount} - {self.status}"

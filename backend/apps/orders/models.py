from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.bidding.models import Bid
from apps.products.models import Product
from apps.users.models import UserAddress
from core.models import BaseModel
from core.utils import generate_order_number


class Order(BaseModel):
    """Order model."""

    class PaymentStatus(models.TextChoices):
        PENDING = 'pending_payment', 'Pending Payment'
        PAID = 'paid', 'Paid'
        REFUNDED = 'refunded', 'Refunded'

    class DeliveryStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        SHIPPED = 'shipped', 'Shipped'
        DELIVERED = 'delivered', 'Delivered'
        CANCELLED = 'cancelled', 'Cancelled'

    order_number = models.CharField(max_length=20, unique=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='orders'
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )
    delivery_status = models.CharField(
        max_length=20,
        choices=DeliveryStatus.choices,
        default=DeliveryStatus.PENDING
    )
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    payment_deadline = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Deadline for payment (for bidding wins)'
    )
    shipping_address = models.ForeignKey(
        UserAddress,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders'
    )
    shipping_address_snapshot = models.JSONField(
        null=True,
        blank=True,
        help_text='Snapshot of shipping address at time of order'
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'orders'
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ['-created_at']

    def __str__(self):
        return f'Order #{self.order_number}'

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = generate_order_number()
        super().save(*args, **kwargs)

    def calculate_totals(self):
        """Calculate order totals from items."""
        self.subtotal = sum(
            item.unit_price * item.quantity
            for item in self.items.all()
        )
        self.total = self.subtotal - self.discount_amount

    @property
    def is_payment_overdue(self):
        if self.payment_deadline and self.payment_status == self.PaymentStatus.PENDING:
            return timezone.now() > self.payment_deadline
        return False

    @property
    def can_cancel(self):
        return self.delivery_status in [
            self.DeliveryStatus.PENDING,
            self.DeliveryStatus.PROCESSING
        ]


class OrderItem(BaseModel):
    """Order item model."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='order_items'
    )
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_bidding_item = models.BooleanField(
        default=False,
        help_text='Whether this item was won through bidding'
    )
    bid = models.ForeignKey(
        Bid,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='order_item'
    )
    product_snapshot = models.JSONField(
        null=True,
        blank=True,
        help_text='Snapshot of product details at time of order'
    )

    class Meta:
        db_table = 'order_items'
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def __str__(self):
        return f'{self.product.name} x {self.quantity}'

    @property
    def line_total(self):
        return self.unit_price * self.quantity

    def save(self, *args, **kwargs):
        # Save product snapshot if not already saved
        if not self.product_snapshot:
            self.product_snapshot = {
                'id': str(self.product.id),
                'name': self.product.name,
                'sku': self.product.sku,
                'price': str(self.product.price),
            }
        super().save(*args, **kwargs)

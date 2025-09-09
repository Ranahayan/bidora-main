from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.products.models import Product
from core.models import BaseModel


class BiddingConfig(BaseModel):
    """Bidding configuration for a product."""

    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'Scheduled'
        ACTIVE = 'active', 'Active'
        ENDED = 'ended', 'Ended'
        CANCELLED = 'cancelled', 'Cancelled'

    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name='bidding_config'
    )
    minimum_bid_value = models.DecimalField(max_digits=10, decimal_places=2)
    bid_increment = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('1.00'),
        help_text='Minimum amount a new bid must exceed the current highest bid'
    )
    maximum_buy_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Optional instant-buy price'
    )
    bidding_start_time = models.DateTimeField()
    bidding_end_time = models.DateTimeField()
    auto_close_on_max_value = models.BooleanField(
        default=True,
        help_text='Automatically end bidding when max value is reached'
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED
    )
    winner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='won_biddings'
    )
    winning_bid = models.ForeignKey(
        'Bid',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+'
    )

    class Meta:
        db_table = 'bidding_configs'
        verbose_name = 'Bidding Configuration'
        verbose_name_plural = 'Bidding Configurations'

    def __str__(self):
        return f'Bidding for {self.product.name}'

    @property
    def is_active(self):
        now = timezone.now()
        return (
            self.status == self.Status.ACTIVE
            and self.bidding_start_time <= now <= self.bidding_end_time
        )

    @property
    def is_scheduled(self):
        return (
            self.status == self.Status.SCHEDULED
            and timezone.now() < self.bidding_start_time
        )

    @property
    def has_ended(self):
        return self.status in [self.Status.ENDED, self.Status.CANCELLED]

    @property
    def time_remaining(self):
        if self.has_ended:
            return 0
        remaining = (self.bidding_end_time - timezone.now()).total_seconds()
        return max(0, int(remaining))

    @property
    def current_highest_bid(self):
        return self.bids.filter(status=Bid.Status.ACTIVE).order_by('-amount').first()

    @property
    def current_price(self):
        highest_bid = self.current_highest_bid
        if highest_bid:
            return highest_bid.amount
        return self.minimum_bid_value

    @property
    def minimum_next_bid(self):
        return self.current_price + self.bid_increment

    @property
    def bid_count(self):
        return self.bids.filter(status=Bid.Status.ACTIVE).count()


class Bid(BaseModel):
    """Individual bid model."""

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        OUTBID = 'outbid', 'Outbid'
        WON = 'won', 'Won'
        CANCELLED = 'cancelled', 'Cancelled'

    bidding_config = models.ForeignKey(
        BiddingConfig,
        on_delete=models.CASCADE,
        related_name='bids'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bids'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_instant_buy = models.BooleanField(
        default=False,
        help_text='Whether this bid was an instant-buy at max value'
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    class Meta:
        db_table = 'bids'
        verbose_name = 'Bid'
        verbose_name_plural = 'Bids'
        ordering = ['-amount', '-created_at']
        indexes = [
            models.Index(fields=['bidding_config', '-amount']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f'{self.user.email} bid ${self.amount} on {self.bidding_config.product.name}'

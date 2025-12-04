from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseModel
from core.utils import generate_referral_code


class ReferralPerson(BaseModel):
    """Influencer/Affiliate who owns referral codes."""

    class PersonType(models.TextChoices):
        INFLUENCER = 'influencer', 'Influencer'
        AFFILIATE = 'affiliate', 'Affiliate'
        MARKETING = 'marketing', 'Marketing Partner'
        SALES_AGENT = 'sales_agent', 'Sales Agent'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'

    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    type = models.CharField(
        max_length=20,
        choices=PersonType.choices,
        default=PersonType.AFFILIATE
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'referral_persons'
        verbose_name = 'Referral Person'
        verbose_name_plural = 'Referral Persons'

    def __str__(self):
        return f'{self.name} ({self.get_type_display()})'

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    @property
    def total_orders(self):
        return self.referral_usages.count()

    @property
    def total_discount_given(self):
        return self.referral_usages.aggregate(
            total=models.Sum('discount_given')
        )['total'] or Decimal('0')

    @property
    def total_sales(self):
        return self.referral_usages.aggregate(
            total=models.Sum('order_total')
        )['total'] or Decimal('0')


class ReferralCode(BaseModel):
    """Referral code linked to a referral person."""

    class DiscountType(models.TextChoices):
        PERCENTAGE = 'percentage', 'Percentage'
        FIXED = 'fixed', 'Fixed Amount'

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'

    code = models.CharField(max_length=20, unique=True)
    referral_person = models.ForeignKey(
        ReferralPerson,
        on_delete=models.CASCADE,
        related_name='referral_codes'
    )
    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices,
        default=DiscountType.PERCENTAGE
    )
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    minimum_order_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Minimum order value required to use this code'
    )
    expiry_date = models.DateField(null=True, blank=True)
    usage_limit = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Maximum number of times this code can be used'
    )
    usage_count = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    class Meta:
        db_table = 'referral_codes'
        verbose_name = 'Referral Code'
        verbose_name_plural = 'Referral Codes'

    def __str__(self):
        return f'{self.code} ({self.referral_person.name})'

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = generate_referral_code()
        self.code = self.code.upper()
        super().save(*args, **kwargs)

    @property
    def is_valid(self):
        """Check if the referral code is currently valid."""
        if self.status != self.Status.ACTIVE:
            return False
        if not self.referral_person.is_active:
            return False
        if self.expiry_date and self.expiry_date < timezone.now().date():
            return False
        if self.usage_limit and self.usage_count >= self.usage_limit:
            return False
        return True

    def calculate_discount(self, order_total):
        """Calculate discount amount for given order total."""
        if self.discount_type == self.DiscountType.PERCENTAGE:
            discount = order_total * (self.discount_value / 100)
        else:
            discount = self.discount_value

        # Discount cannot exceed order total
        return min(discount, order_total)

    def can_apply_to_order(self, order_total):
        """Check if code can be applied to an order."""
        if not self.is_valid:
            return False, 'Referral code is not valid.'

        if self.minimum_order_value and order_total < self.minimum_order_value:
            return False, f'Minimum order value of ${self.minimum_order_value} required.'

        return True, None


class ReferralUsage(BaseModel):
    """Track referral code usage per order."""

    order = models.OneToOneField(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='referral_usage'
    )
    referral_code = models.ForeignKey(
        ReferralCode,
        on_delete=models.PROTECT,
        related_name='usages'
    )
    referral_person = models.ForeignKey(
        ReferralPerson,
        on_delete=models.PROTECT,
        related_name='referral_usages'
    )
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='referral_usages'
    )
    discount_given = models.DecimalField(max_digits=10, decimal_places=2)
    order_total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'referral_usage'
        verbose_name = 'Referral Usage'
        verbose_name_plural = 'Referral Usages'

    def __str__(self):
        return f'{self.referral_code.code} - Order #{self.order.order_number}'

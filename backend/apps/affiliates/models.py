from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.referrals.models import ReferralPerson
from core.models import BaseModel


class AffiliateApplication(BaseModel):
    """Affiliate/Influencer application model."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending Review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    class FollowerTier(models.TextChoices):
        MICRO = 'micro', 'Micro (1K-10K)'
        MID = 'mid', 'Mid-Tier (10K-100K)'
        MACRO = 'macro', 'Macro (100K-500K)'
        MEGA = 'mega', 'Mega (500K+)'

    class Niche(models.TextChoices):
        FASHION = 'fashion', 'Fashion'
        LIFESTYLE = 'lifestyle', 'Lifestyle'
        BEAUTY = 'beauty', 'Beauty'
        TECH = 'tech', 'Tech'
        FOOD = 'food', 'Food'
        TRAVEL = 'travel', 'Travel'
        FITNESS = 'fitness', 'Fitness'
        OTHER = 'other', 'Other'

    # Personal Info
    full_name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='Pakistan')

    # Social Media Info
    instagram_handle = models.CharField(max_length=100, blank=True)
    instagram_followers = models.PositiveIntegerField(default=0)
    tiktok_handle = models.CharField(max_length=100, blank=True)
    tiktok_followers = models.PositiveIntegerField(default=0)
    youtube_channel = models.CharField(max_length=200, blank=True)
    youtube_subscribers = models.PositiveIntegerField(default=0)
    facebook_page = models.CharField(max_length=200, blank=True)
    facebook_followers = models.PositiveIntegerField(default=0)

    # Additional Info
    niche = models.CharField(
        max_length=20,
        choices=Niche.choices,
        default=Niche.LIFESTYLE
    )
    why_join = models.TextField(
        help_text='Why do you want to join our affiliate program?'
    )
    promotion_plan = models.TextField(
        help_text='How do you plan to promote our products?'
    )

    # Status & Admin
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    follower_tier = models.CharField(
        max_length=20,
        choices=FollowerTier.choices,
        blank=True
    )
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('5.00'),
        help_text='Commission percentage for this affiliate'
    )
    admin_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_affiliates'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    # Link to referral system (created after approval)
    referral_person = models.OneToOneField(
        ReferralPerson,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='affiliate_application'
    )

    class Meta:
        db_table = 'affiliate_applications'
        verbose_name = 'Affiliate Application'
        verbose_name_plural = 'Affiliate Applications'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} ({self.email})'

    @property
    def total_followers(self):
        """Calculate total followers across all platforms."""
        return (
            self.instagram_followers +
            self.tiktok_followers +
            self.youtube_subscribers +
            self.facebook_followers
        )

    @property
    def primary_platform(self):
        """Determine the primary platform based on highest follower count."""
        platforms = {
            'instagram': self.instagram_followers,
            'tiktok': self.tiktok_followers,
            'youtube': self.youtube_subscribers,
            'facebook': self.facebook_followers,
        }
        if max(platforms.values()) == 0:
            return None
        return max(platforms, key=platforms.get)

    def calculate_tier(self):
        """Calculate follower tier based on total followers."""
        total = self.total_followers
        if total >= 500000:
            return self.FollowerTier.MEGA
        elif total >= 100000:
            return self.FollowerTier.MACRO
        elif total >= 10000:
            return self.FollowerTier.MID
        elif total >= 1000:
            return self.FollowerTier.MICRO
        return ''

    def get_tier_commission_rate(self):
        """Get recommended commission rate based on tier."""
        tier_rates = {
            self.FollowerTier.MICRO: Decimal('5.00'),
            self.FollowerTier.MID: Decimal('7.00'),
            self.FollowerTier.MACRO: Decimal('10.00'),
            self.FollowerTier.MEGA: Decimal('12.00'),
        }
        tier = self.calculate_tier()
        return tier_rates.get(tier, Decimal('5.00'))

    def save(self, *args, **kwargs):
        # Auto-calculate tier on save
        if not self.follower_tier:
            self.follower_tier = self.calculate_tier()
        super().save(*args, **kwargs)

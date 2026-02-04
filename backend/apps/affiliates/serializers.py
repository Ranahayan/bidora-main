from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from rest_framework import serializers

from apps.referrals.models import ReferralCode, ReferralPerson
from core.utils import generate_referral_code
from .models import AffiliateApplication


def send_affiliate_approval_email(application, referral_code):
    """Send email notification when affiliate is approved."""
    subject = 'Congratulations! Your Bidora Affiliate Application is Approved!'

    message = f"""
Dear {application.full_name},

Great news! Your application to join the Bidora Affiliate Program has been approved.

Here are your affiliate details:

Referral Code: {referral_code}
Commission Rate: {application.commission_rate}%
Tier: {application.get_follower_tier_display()}

Your affiliate link:
{settings.FRONTEND_URL}/ref/{referral_code}

Share this link with your audience and earn {application.commission_rate}% commission on every sale!

You can check your referral stats and earnings anytime by visiting:
{settings.FRONTEND_URL}/affiliate

Click "Check Status" and enter your email to see your dashboard.

Thank you for partnering with Bidora!

Best regards,
The Bidora Team
"""

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[application.email],
            fail_silently=True,
        )
    except Exception:
        # Log error but don't fail the approval
        pass


def send_affiliate_rejection_email(application):
    """Send email notification when affiliate is rejected."""
    subject = 'Update on Your Bidora Affiliate Application'

    message = f"""
Dear {application.full_name},

Thank you for your interest in joining the Bidora Affiliate Program.

After careful review, we regret to inform you that we are unable to approve your application at this time.

This decision may be due to various factors, and we encourage you to reapply after 30 days with updated information about your social media presence and engagement.

If you have any questions, please feel free to reach out to us.

Thank you for your understanding.

Best regards,
The Bidora Team
"""

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[application.email],
            fail_silently=True,
        )
    except Exception:
        # Log error but don't fail the rejection
        pass


class AffiliateApplicationSerializer(serializers.ModelSerializer):
    """Serializer for public affiliate application submission."""

    class Meta:
        model = AffiliateApplication
        fields = [
            'id', 'full_name', 'email', 'phone', 'city', 'country',
            'instagram_handle', 'instagram_followers',
            'tiktok_handle', 'tiktok_followers',
            'youtube_channel', 'youtube_subscribers',
            'facebook_page', 'facebook_followers',
            'niche', 'why_join', 'promotion_plan',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def validate_email(self, value):
        if AffiliateApplication.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                'An application with this email already exists.'
            )
        return value.lower()

    def validate(self, data):
        # At least one social media account is required
        social_fields = [
            'instagram_handle', 'tiktok_handle',
            'youtube_channel', 'facebook_page'
        ]
        has_social = any(data.get(field) for field in social_fields)
        if not has_social:
            raise serializers.ValidationError(
                'At least one social media account is required.'
            )
        return data


class AffiliateStatusCheckSerializer(serializers.Serializer):
    """Serializer for checking application status."""

    email = serializers.EmailField()


class AffiliateStatusResponseSerializer(serializers.ModelSerializer):
    """Serializer for status check response."""

    referral_code = serializers.SerializerMethodField()
    tier_display = serializers.CharField(source='get_follower_tier_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = AffiliateApplication
        fields = [
            'id', 'full_name', 'email', 'status', 'status_display',
            'follower_tier', 'tier_display', 'commission_rate',
            'referral_code', 'created_at', 'reviewed_at'
        ]

    def get_referral_code(self, obj):
        if obj.referral_person and obj.status == AffiliateApplication.Status.APPROVED:
            code = obj.referral_person.referral_codes.filter(
                status=ReferralCode.Status.ACTIVE
            ).first()
            if code:
                return {
                    'code': code.code,
                    'discount_value': str(code.discount_value),
                    'usage_count': code.usage_count,
                }
        return None


class AdminAffiliateListSerializer(serializers.ModelSerializer):
    """Serializer for admin affiliate list view."""

    total_followers = serializers.ReadOnlyField()
    primary_platform = serializers.ReadOnlyField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    niche_display = serializers.CharField(source='get_niche_display', read_only=True)
    tier_display = serializers.CharField(source='get_follower_tier_display', read_only=True)

    class Meta:
        model = AffiliateApplication
        fields = [
            'id', 'full_name', 'email', 'phone', 'city', 'country',
            'niche', 'niche_display',
            'status', 'status_display',
            'follower_tier', 'tier_display',
            'total_followers', 'primary_platform',
            'commission_rate', 'created_at', 'reviewed_at'
        ]


class AdminAffiliateDetailSerializer(serializers.ModelSerializer):
    """Serializer for admin affiliate detail view."""

    total_followers = serializers.ReadOnlyField()
    primary_platform = serializers.ReadOnlyField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    niche_display = serializers.CharField(source='get_niche_display', read_only=True)
    tier_display = serializers.CharField(source='get_follower_tier_display', read_only=True)
    recommended_commission = serializers.SerializerMethodField()
    referral_code = serializers.SerializerMethodField()
    reviewed_by_name = serializers.CharField(
        source='reviewed_by.email', read_only=True, default=None
    )

    class Meta:
        model = AffiliateApplication
        fields = [
            'id', 'full_name', 'email', 'phone', 'city', 'country',
            'instagram_handle', 'instagram_followers',
            'tiktok_handle', 'tiktok_followers',
            'youtube_channel', 'youtube_subscribers',
            'facebook_page', 'facebook_followers',
            'niche', 'niche_display',
            'why_join', 'promotion_plan',
            'status', 'status_display',
            'follower_tier', 'tier_display',
            'total_followers', 'primary_platform',
            'commission_rate', 'recommended_commission',
            'admin_notes', 'reviewed_by_name', 'reviewed_at',
            'referral_code', 'created_at', 'updated_at'
        ]

    def get_recommended_commission(self, obj):
        return str(obj.get_tier_commission_rate())

    def get_referral_code(self, obj):
        if obj.referral_person:
            code = obj.referral_person.referral_codes.filter(
                status=ReferralCode.Status.ACTIVE
            ).first()
            if code:
                return {
                    'code': code.code,
                    'discount_value': str(code.discount_value),
                    'discount_type': code.discount_type,
                    'usage_count': code.usage_count,
                }
        return None


class AffiliateReviewSerializer(serializers.Serializer):
    """Serializer for approving/rejecting affiliate applications."""

    action = serializers.ChoiceField(choices=['approve', 'reject'])
    commission_rate = serializers.DecimalField(
        max_digits=5, decimal_places=2, required=False
    )
    admin_notes = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        if data['action'] == 'approve' and 'commission_rate' not in data:
            # Use recommended rate if not provided
            data['commission_rate'] = None
        return data

    def save(self, application, user):
        action = self.validated_data['action']
        admin_notes = self.validated_data.get('admin_notes', '')
        commission_rate = self.validated_data.get('commission_rate')

        if action == 'approve':
            # Calculate commission rate if not provided
            if commission_rate is None:
                commission_rate = application.get_tier_commission_rate()

            # Create ReferralPerson
            referral_person = ReferralPerson.objects.create(
                name=application.full_name,
                email=application.email,
                phone=application.phone,
                type=ReferralPerson.PersonType.INFLUENCER,
                status=ReferralPerson.Status.ACTIVE,
                notes=f'Approved affiliate. Tier: {application.get_follower_tier_display()}'
            )

            # Create ReferralCode
            referral_code = generate_referral_code()
            ReferralCode.objects.create(
                referral_person=referral_person,
                code=referral_code,
                discount_type=ReferralCode.DiscountType.PERCENTAGE,
                discount_value=commission_rate,
                status=ReferralCode.Status.ACTIVE
            )

            application.status = AffiliateApplication.Status.APPROVED
            application.referral_person = referral_person
            application.commission_rate = commission_rate

            # Save before sending email so the application has the updated status
            application.admin_notes = admin_notes
            application.reviewed_by = user
            application.reviewed_at = timezone.now()
            application.save()

            # Send approval email
            send_affiliate_approval_email(application, referral_code)

            return application

        elif action == 'reject':
            application.status = AffiliateApplication.Status.REJECTED

            application.admin_notes = admin_notes
            application.reviewed_by = user
            application.reviewed_at = timezone.now()
            application.save()

            # Send rejection email
            send_affiliate_rejection_email(application)

            return application

        application.admin_notes = admin_notes
        application.reviewed_by = user
        application.reviewed_at = timezone.now()
        application.save()

        return application

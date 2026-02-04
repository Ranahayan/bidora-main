from django.contrib import admin

from .models import AffiliateApplication


@admin.register(AffiliateApplication)
class AffiliateApplicationAdmin(admin.ModelAdmin):
    list_display = [
        'full_name', 'email', 'status', 'follower_tier',
        'total_followers', 'niche', 'commission_rate', 'created_at'
    ]
    list_filter = ['status', 'follower_tier', 'niche', 'country']
    search_fields = ['full_name', 'email', 'instagram_handle', 'tiktok_handle']
    readonly_fields = [
        'total_followers', 'primary_platform', 'created_at',
        'updated_at', 'reviewed_at', 'reviewed_by'
    ]
    fieldsets = (
        ('Personal Information', {
            'fields': ('full_name', 'email', 'phone', 'city', 'country')
        }),
        ('Social Media', {
            'fields': (
                ('instagram_handle', 'instagram_followers'),
                ('tiktok_handle', 'tiktok_followers'),
                ('youtube_channel', 'youtube_subscribers'),
                ('facebook_page', 'facebook_followers'),
                'total_followers', 'primary_platform',
            )
        }),
        ('Application Details', {
            'fields': ('niche', 'why_join', 'promotion_plan')
        }),
        ('Review Status', {
            'fields': (
                'status', 'follower_tier', 'commission_rate',
                'admin_notes', 'reviewed_by', 'reviewed_at', 'referral_person'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def total_followers(self, obj):
        return obj.total_followers
    total_followers.short_description = 'Total Followers'

    def primary_platform(self, obj):
        return obj.primary_platform
    primary_platform.short_description = 'Primary Platform'

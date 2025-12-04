from django.contrib import admin

from .models import ReferralCode, ReferralPerson, ReferralUsage


class ReferralCodeInline(admin.TabularInline):
    model = ReferralCode
    extra = 1
    readonly_fields = ['usage_count']


@admin.register(ReferralPerson)
class ReferralPersonAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'type', 'status', 'total_orders', 'total_sales', 'created_at']
    list_filter = ['status', 'type']
    search_fields = ['name', 'email']
    inlines = [ReferralCodeInline]


@admin.register(ReferralCode)
class ReferralCodeAdmin(admin.ModelAdmin):
    list_display = [
        'code', 'referral_person', 'discount_type', 'discount_value',
        'usage_count', 'usage_limit', 'expiry_date', 'status'
    ]
    list_filter = ['status', 'discount_type', 'referral_person']
    search_fields = ['code', 'referral_person__name']
    readonly_fields = ['usage_count']


@admin.register(ReferralUsage)
class ReferralUsageAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'referral_code', 'referral_person', 'customer',
        'discount_given', 'order_total', 'created_at'
    ]
    list_filter = ['referral_person', 'referral_code']
    search_fields = ['order__order_number', 'customer__email']
    readonly_fields = [
        'order', 'referral_code', 'referral_person',
        'customer', 'discount_given', 'order_total'
    ]

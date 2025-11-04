from django.contrib import admin

from .models import PaymentGatewayConfig, Payment, Refund


@admin.register(PaymentGatewayConfig)
class PaymentGatewayConfigAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'display_name', 'gateway_type',
        'is_active', 'is_default', 'priority', 'created_at'
    ]
    list_filter = ['gateway_type', 'is_active', 'is_default']
    search_fields = ['name', 'display_name']
    ordering = ['-priority', 'name']

    fieldsets = (
        (None, {
            'fields': ('name', 'display_name', 'gateway_type')
        }),
        ('Status', {
            'fields': ('is_active', 'is_default', 'priority')
        }),
        ('Credentials', {
            'fields': ('credentials',),
            'classes': ('collapse',),
            'description': 'API keys and secrets. Handle with care!'
        }),
        ('Settings', {
            'fields': ('settings', 'supported_currencies', 'supported_countries'),
            'classes': ('collapse',),
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'order_number', 'gateway_name', 'amount',
        'currency', 'status', 'paid_at', 'created_at'
    ]
    list_filter = ['status', 'gateway_config', 'currency']
    search_fields = ['order__order_number', 'gateway_payment_id']
    readonly_fields = [
        'order', 'gateway_config', 'amount', 'currency',
        'gateway_payment_id', 'client_secret', 'gateway_response',
        'paid_at', 'created_at', 'updated_at'
    ]
    ordering = ['-created_at']

    def order_number(self, obj):
        return obj.order.order_number
    order_number.short_description = 'Order'

    def gateway_name(self, obj):
        return obj.gateway_config.display_name
    gateway_name.short_description = 'Gateway'


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'payment_id', 'amount', 'status',
        'processed_by', 'processed_at', 'created_at'
    ]
    list_filter = ['status']
    search_fields = ['payment__order__order_number', 'gateway_refund_id']
    readonly_fields = [
        'payment', 'gateway_refund_id', 'gateway_response',
        'processed_at', 'created_at', 'updated_at'
    ]
    ordering = ['-created_at']

    def payment_id(self, obj):
        return str(obj.payment.id)[:8]
    payment_id.short_description = 'Payment'

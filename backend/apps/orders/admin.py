from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'unit_price', 'is_bidding_item', 'bid']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_number', 'user', 'payment_status', 'delivery_status',
        'subtotal', 'discount_amount', 'total', 'created_at'
    ]
    list_filter = ['payment_status', 'delivery_status']
    search_fields = ['order_number', 'user__email']
    readonly_fields = ['order_number', 'subtotal', 'discount_amount', 'total']
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'quantity', 'unit_price', 'is_bidding_item']
    list_filter = ['is_bidding_item']
    search_fields = ['order__order_number', 'product__name']

from django.contrib import admin

from .models import Bid, BiddingConfig


class BidInline(admin.TabularInline):
    model = Bid
    extra = 0
    readonly_fields = ['user', 'amount', 'is_instant_buy', 'status', 'created_at']
    can_delete = False


@admin.register(BiddingConfig)
class BiddingConfigAdmin(admin.ModelAdmin):
    list_display = [
        'product', 'minimum_bid_value', 'maximum_buy_value',
        'status', 'bidding_start_time', 'bidding_end_time',
        'winner', 'created_at'
    ]
    list_filter = ['status']
    search_fields = ['product__name', 'product__sku']
    readonly_fields = ['winner', 'winning_bid']
    inlines = [BidInline]


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'bidding_config', 'amount',
        'is_instant_buy', 'status', 'created_at'
    ]
    list_filter = ['status', 'is_instant_buy']
    search_fields = ['user__email', 'bidding_config__product__name']
    readonly_fields = ['user', 'bidding_config', 'amount', 'is_instant_buy']

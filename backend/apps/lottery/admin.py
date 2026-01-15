from django.contrib import admin

from .models import Lottery, LotteryTicket


class LotteryTicketInline(admin.TabularInline):
    model = LotteryTicket
    extra = 0
    readonly_fields = ['ticket_number', 'user', 'purchase_price', 'is_winner', 'created_at']
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Lottery)
class LotteryAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'product', 'ticket_price', 'status',
        'total_tickets_sold', 'total_revenue',
        'start_time', 'end_time', 'winner'
    ]
    list_filter = ['status', 'created_at']
    search_fields = ['title', 'product__name']
    readonly_fields = [
        'total_tickets_sold', 'total_participants', 'total_revenue',
        'winner', 'winning_ticket', 'draw_time', 'created_at', 'updated_at'
    ]
    inlines = [LotteryTicketInline]

    fieldsets = (
        (None, {
            'fields': ('product', 'title', 'description')
        }),
        ('Ticket Settings', {
            'fields': (
                'ticket_price', 'max_tickets', 'max_tickets_per_user',
                'min_tickets_to_draw'
            )
        }),
        ('Schedule', {
            'fields': ('start_time', 'end_time', 'status')
        }),
        ('Results', {
            'fields': (
                'winner', 'winning_ticket', 'draw_time',
                'total_tickets_sold', 'total_participants', 'total_revenue'
            )
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(LotteryTicket)
class LotteryTicketAdmin(admin.ModelAdmin):
    list_display = [
        'ticket_number', 'lottery', 'user', 'purchase_price',
        'is_winner', 'created_at'
    ]
    list_filter = ['is_winner', 'created_at', 'lottery']
    search_fields = ['ticket_number', 'user__email', 'lottery__title']
    readonly_fields = ['ticket_number', 'created_at']

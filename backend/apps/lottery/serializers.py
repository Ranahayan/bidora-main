from decimal import Decimal

from django.utils import timezone
from rest_framework import serializers

from apps.products.serializers import ProductListSerializer
from .models import Lottery, LotteryTicket


class LotteryTicketSerializer(serializers.ModelSerializer):
    """Serializer for lottery tickets."""

    user_email = serializers.CharField(source='user.email', read_only=True)
    lottery_title = serializers.CharField(source='lottery.title', read_only=True)

    class Meta:
        model = LotteryTicket
        fields = [
            'id', 'lottery', 'lottery_title', 'user', 'user_email',
            'ticket_number', 'purchase_price', 'is_winner', 'created_at'
        ]
        read_only_fields = ['id', 'ticket_number', 'is_winner', 'created_at']


class LotteryListSerializer(serializers.ModelSerializer):
    """Serializer for lottery listing."""

    product_name = serializers.CharField(source='product.name', read_only=True)
    product_image = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    is_ended = serializers.BooleanField(read_only=True)
    time_remaining_seconds = serializers.SerializerMethodField()
    tickets_available = serializers.IntegerField(read_only=True)

    class Meta:
        model = Lottery
        fields = [
            'id', 'title', 'product', 'product_name', 'product_image',
            'ticket_price', 'total_tickets_sold', 'total_participants',
            'max_tickets', 'tickets_available', 'show_stats',
            'start_time', 'end_time', 'status', 'status_display',
            'is_active', 'is_ended', 'time_remaining_seconds',
            'created_at'
        ]

    def get_product_image(self, obj):
        if obj.product.primary_image:
            return obj.product.primary_image.image.url
        return None

    def get_time_remaining_seconds(self, obj):
        if obj.is_ended:
            return 0
        remaining = obj.end_time - timezone.now()
        return max(0, int(remaining.total_seconds()))


class LotteryDetailSerializer(serializers.ModelSerializer):
    """Serializer for lottery detail."""

    product = ProductListSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    is_ended = serializers.BooleanField(read_only=True)
    time_remaining_seconds = serializers.SerializerMethodField()
    tickets_available = serializers.IntegerField(read_only=True)
    winner_info = serializers.SerializerMethodField()
    my_tickets = serializers.SerializerMethodField()
    my_ticket_count = serializers.SerializerMethodField()

    class Meta:
        model = Lottery
        fields = [
            'id', 'title', 'description', 'product',
            'ticket_price', 'max_tickets', 'max_tickets_per_user',
            'min_tickets_to_draw', 'tickets_available', 'show_stats',
            'total_tickets_sold', 'total_participants', 'total_revenue',
            'start_time', 'end_time', 'draw_time',
            'status', 'status_display', 'is_active', 'is_ended',
            'time_remaining_seconds', 'winner_info',
            'my_tickets', 'my_ticket_count',
            'created_at', 'updated_at'
        ]

    def get_time_remaining_seconds(self, obj):
        if obj.is_ended:
            return 0
        remaining = obj.end_time - timezone.now()
        return max(0, int(remaining.total_seconds()))

    def get_winner_info(self, obj):
        if obj.winner and obj.status == Lottery.Status.COMPLETED:
            return {
                'id': str(obj.winner.id),
                'email': obj.winner.email,
                'ticket_number': obj.winning_ticket.ticket_number if obj.winning_ticket else None
            }
        return None

    def get_my_tickets(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            tickets = obj.tickets.filter(user=request.user)
            return LotteryTicketSerializer(tickets, many=True).data
        return []

    def get_my_ticket_count(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.tickets.filter(user=request.user).count()
        return 0


class BuyTicketsSerializer(serializers.Serializer):
    """Serializer for buying lottery tickets."""

    quantity = serializers.IntegerField(min_value=1, max_value=100)

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError('Must buy at least 1 ticket')
        if value > 100:
            raise serializers.ValidationError('Cannot buy more than 100 tickets at once')
        return value


# Admin Serializers

class AdminLotteryListSerializer(serializers.ModelSerializer):
    """Admin serializer for lottery listing."""

    product_name = serializers.CharField(source='product.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    winner_email = serializers.CharField(source='winner.email', read_only=True)

    class Meta:
        model = Lottery
        fields = [
            'id', 'title', 'product', 'product_name',
            'ticket_price', 'total_tickets_sold', 'total_participants',
            'total_revenue', 'max_tickets', 'show_stats',
            'start_time', 'end_time', 'draw_time',
            'status', 'status_display',
            'winner', 'winner_email',
            'created_at'
        ]


class AdminLotteryDetailSerializer(serializers.ModelSerializer):
    """Admin serializer for lottery detail."""

    product = ProductListSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    winner_info = serializers.SerializerMethodField()
    participants = serializers.SerializerMethodField()
    tickets_available = serializers.IntegerField(read_only=True)
    cancellation_reason = serializers.CharField(read_only=True)
    draw_conducted_at = serializers.DateTimeField(source='draw_time', read_only=True)

    class Meta:
        model = Lottery
        fields = [
            'id', 'title', 'description', 'product',
            'ticket_price', 'max_tickets', 'max_tickets_per_user',
            'min_tickets_to_draw', 'tickets_available', 'show_stats',
            'total_tickets_sold', 'total_participants', 'total_revenue',
            'start_time', 'end_time', 'draw_time', 'draw_conducted_at',
            'status', 'status_display', 'cancellation_reason',
            'winner', 'winner_info', 'winning_ticket',
            'participants',
            'created_at', 'updated_at'
        ]

    def get_winner_info(self, obj):
        if obj.winner:
            return {
                'id': str(obj.winner.id),
                'email': obj.winner.email,
                'ticket_number': obj.winning_ticket.ticket_number if obj.winning_ticket else None
            }
        return None

    def get_participants(self, obj):
        """Get participant summary with ticket counts."""
        from django.db.models import Count
        participants = obj.tickets.values(
            'user__id', 'user__email'
        ).annotate(
            ticket_count=Count('id')
        ).order_by('-ticket_count')[:50]

        return [
            {
                'user_id': str(p['user__id']),
                'email': p['user__email'],
                'ticket_count': p['ticket_count']
            }
            for p in participants
        ]


class AdminLotteryCreateSerializer(serializers.ModelSerializer):
    """Admin serializer for creating lottery."""

    class Meta:
        model = Lottery
        fields = [
            'product', 'title', 'description',
            'ticket_price', 'max_tickets', 'max_tickets_per_user',
            'min_tickets_to_draw', 'show_stats',
            'start_time', 'end_time', 'status'
        ]

    def validate(self, data):
        if data.get('start_time') and data.get('end_time'):
            if data['start_time'] >= data['end_time']:
                raise serializers.ValidationError({
                    'end_time': 'End time must be after start time'
                })
        return data

    def validate_ticket_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('Ticket price must be greater than 0')
        return value


class AdminLotteryUpdateSerializer(serializers.ModelSerializer):
    """Admin serializer for updating lottery."""

    class Meta:
        model = Lottery
        fields = [
            'title', 'description',
            'ticket_price', 'max_tickets', 'max_tickets_per_user',
            'min_tickets_to_draw', 'show_stats',
            'start_time', 'end_time'
        ]

    def validate(self, data):
        instance = self.instance
        start_time = data.get('start_time', instance.start_time)
        end_time = data.get('end_time', instance.end_time)

        if start_time >= end_time:
            raise serializers.ValidationError({
                'end_time': 'End time must be after start time'
            })

        # Don't allow changing times if lottery has started and has tickets
        if instance.status == Lottery.Status.ACTIVE and instance.total_tickets_sold > 0:
            if 'start_time' in data or 'end_time' in data:
                raise serializers.ValidationError(
                    'Cannot change times for active lottery with sold tickets'
                )

        return data

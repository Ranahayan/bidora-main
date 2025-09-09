from django.utils import timezone
from rest_framework import serializers

from apps.products.serializers import ProductListSerializer
from apps.users.serializers import UserSerializer
from .models import Bid, BiddingConfig


class BidSerializer(serializers.ModelSerializer):
    """Serializer for bids."""

    user = UserSerializer(read_only=True)

    class Meta:
        model = Bid
        fields = [
            'id', 'user', 'amount', 'is_instant_buy',
            'status', 'created_at'
        ]


class BidHistorySerializer(serializers.ModelSerializer):
    """Serializer for bid history (public view with limited user info)."""

    user_name = serializers.SerializerMethodField()

    class Meta:
        model = Bid
        fields = ['id', 'user_name', 'amount', 'is_instant_buy', 'created_at']

    def get_user_name(self, obj):
        # Mask the email for privacy
        email = obj.user.email
        parts = email.split('@')
        if len(parts) == 2:
            name = parts[0]
            if len(name) > 2:
                return f'{name[:2]}***@{parts[1]}'
        return '***@***'


class BiddingConfigSerializer(serializers.ModelSerializer):
    """Serializer for bidding configuration."""

    product = ProductListSerializer(read_only=True)
    current_price = serializers.ReadOnlyField()
    minimum_next_bid = serializers.ReadOnlyField()
    time_remaining = serializers.ReadOnlyField()
    bid_count = serializers.ReadOnlyField()
    is_active = serializers.ReadOnlyField()
    has_ended = serializers.ReadOnlyField()
    highest_bid = serializers.SerializerMethodField()
    winner = UserSerializer(read_only=True)

    class Meta:
        model = BiddingConfig
        fields = [
            'id', 'product', 'minimum_bid_value', 'bid_increment',
            'maximum_buy_value', 'bidding_start_time', 'bidding_end_time',
            'auto_close_on_max_value', 'status', 'current_price',
            'minimum_next_bid', 'time_remaining', 'bid_count',
            'is_active', 'has_ended', 'highest_bid', 'winner',
            'created_at', 'updated_at'
        ]

    def get_highest_bid(self, obj):
        highest = obj.current_highest_bid
        if highest:
            return BidHistorySerializer(highest).data
        return None


class BiddingConfigListSerializer(serializers.ModelSerializer):
    """Serializer for bidding list view."""

    product = ProductListSerializer(read_only=True)
    current_price = serializers.ReadOnlyField()
    time_remaining = serializers.ReadOnlyField()
    bid_count = serializers.ReadOnlyField()
    is_active = serializers.ReadOnlyField()

    class Meta:
        model = BiddingConfig
        fields = [
            'id', 'product', 'minimum_bid_value', 'maximum_buy_value',
            'bidding_start_time', 'bidding_end_time', 'status',
            'current_price', 'time_remaining', 'bid_count', 'is_active'
        ]


class BiddingConfigCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating bidding configuration."""

    class Meta:
        model = BiddingConfig
        fields = [
            'product', 'minimum_bid_value', 'bid_increment',
            'maximum_buy_value', 'bidding_start_time', 'bidding_end_time',
            'auto_close_on_max_value'
        ]

    def validate_product(self, value):
        if hasattr(value, 'bidding_config'):
            raise serializers.ValidationError(
                'This product already has a bidding configuration.'
            )
        return value

    def validate(self, attrs):
        start_time = attrs.get('bidding_start_time')
        end_time = attrs.get('bidding_end_time')

        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError({
                'bidding_end_time': 'End time must be after start time.'
            })

        max_value = attrs.get('maximum_buy_value')
        min_value = attrs.get('minimum_bid_value')

        if max_value and min_value and max_value <= min_value:
            raise serializers.ValidationError({
                'maximum_buy_value': 'Maximum buy value must be greater than minimum bid value.'
            })

        return attrs


class BiddingConfigUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating bidding configuration."""

    class Meta:
        model = BiddingConfig
        fields = [
            'minimum_bid_value', 'bid_increment', 'maximum_buy_value',
            'bidding_start_time', 'bidding_end_time', 'auto_close_on_max_value'
        ]

    def validate(self, attrs):
        instance = self.instance
        start_time = attrs.get('bidding_start_time', instance.bidding_start_time)
        end_time = attrs.get('bidding_end_time', instance.bidding_end_time)

        if start_time >= end_time:
            raise serializers.ValidationError({
                'bidding_end_time': 'End time must be after start time.'
            })

        # Cannot modify if bidding has started and has bids
        if instance.is_active and instance.bid_count > 0:
            raise serializers.ValidationError(
                'Cannot modify bidding configuration after bids have been placed.'
            )

        return attrs


class PlaceBidSerializer(serializers.Serializer):
    """Serializer for placing a bid."""

    amount = serializers.DecimalField(max_digits=10, decimal_places=2)

    def validate_amount(self, value):
        bidding_config = self.context.get('bidding_config')
        user = self.context.get('user')

        if not bidding_config.is_active:
            raise serializers.ValidationError('Bidding is not active.')

        if value < bidding_config.minimum_next_bid:
            raise serializers.ValidationError(
                f'Bid must be at least ${bidding_config.minimum_next_bid}'
            )

        # Check if user is the current highest bidder
        highest_bid = bidding_config.current_highest_bid
        if highest_bid and highest_bid.user == user:
            raise serializers.ValidationError(
                'You are already the highest bidder.'
            )

        return value


class InstantBuySerializer(serializers.Serializer):
    """Serializer for instant buy at max value."""

    def validate(self, attrs):
        bidding_config = self.context.get('bidding_config')

        if not bidding_config.is_active:
            raise serializers.ValidationError('Bidding is not active.')

        if not bidding_config.maximum_buy_value:
            raise serializers.ValidationError(
                'Instant buy is not available for this product.'
            )

        return attrs


class UserBidSerializer(serializers.ModelSerializer):
    """Serializer for user's bid history."""

    product_name = serializers.CharField(source='bidding_config.product.name')
    product_id = serializers.UUIDField(source='bidding_config.product.id')
    bidding_status = serializers.CharField(source='bidding_config.status')

    class Meta:
        model = Bid
        fields = [
            'id', 'product_id', 'product_name', 'amount',
            'is_instant_buy', 'status', 'bidding_status', 'created_at'
        ]

from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from apps.products.models import Product
from apps.referrals.models import ReferralCode, ReferralUsage
from apps.users.serializers import UserAddressSerializer
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for order items."""

    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    product_image = serializers.SerializerMethodField()
    line_total = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'product_name', 'product_sku', 'product_image',
            'quantity', 'unit_price', 'line_total',
            'is_bidding_item', 'product_snapshot', 'created_at'
        ]

    def get_product_image(self, obj):
        if obj.product and obj.product.primary_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.product.primary_image.image.url)
            return obj.product.primary_image.image.url
        return None


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for orders."""

    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = UserAddressSerializer(read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    delivery_status_display = serializers.CharField(source='get_delivery_status_display', read_only=True)
    is_payment_overdue = serializers.ReadOnlyField()
    referral_code = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'payment_status', 'payment_status_display',
            'delivery_status', 'delivery_status_display',
            'subtotal', 'discount_amount', 'total',
            'payment_deadline', 'is_payment_overdue',
            'shipping_address', 'shipping_address_snapshot',
            'notes', 'items', 'referral_code',
            'created_at', 'updated_at'
        ]

    def get_referral_code(self, obj):
        if hasattr(obj, 'referral_usage'):
            return obj.referral_usage.referral_code.code
        return None


class OrderListSerializer(serializers.ModelSerializer):
    """Serializer for order list view."""

    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    delivery_status_display = serializers.CharField(source='get_delivery_status_display', read_only=True)
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'payment_status', 'payment_status_display',
            'delivery_status', 'delivery_status_display',
            'total', 'item_count', 'created_at'
        ]

    def get_item_count(self, obj):
        return obj.items.count()


class CartItemSerializer(serializers.Serializer):
    """Serializer for cart items in order creation."""

    product_id = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class OrderCreateSerializer(serializers.Serializer):
    """Serializer for creating an order."""

    items = CartItemSerializer(many=True)
    # Support both saved address ID and raw address fields
    shipping_address_id = serializers.UUIDField(required=False, allow_null=True)
    # Raw address fields (used when shipping_address_id is not provided)
    shipping_address = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    state = serializers.CharField(max_length=100, required=False, allow_blank=True)
    postal_code = serializers.CharField(max_length=20, required=False, allow_blank=True)
    country = serializers.CharField(max_length=100, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    referral_code = serializers.CharField(max_length=20, required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError('At least one item is required.')
        return value

    def validate_shipping_address_id(self, value):
        if value:
            user = self.context['request'].user
            if not user.addresses.filter(id=value).exists():
                raise serializers.ValidationError('Invalid shipping address.')
        return value

    def validate(self, data):
        # Require either shipping_address_id or raw address fields
        has_address_id = data.get('shipping_address_id')
        has_raw_address = data.get('shipping_address') and data.get('city')

        if not has_address_id and not has_raw_address:
            raise serializers.ValidationError({
                'shipping_address': 'Either a saved address ID or address details are required.'
            })
        return data

    def validate_referral_code(self, value):
        if value:
            try:
                code = ReferralCode.objects.get(code=value.upper())
                if not code.is_valid:
                    raise serializers.ValidationError('Referral code is expired or inactive.')
                return value.upper()
            except ReferralCode.DoesNotExist:
                raise serializers.ValidationError('Invalid referral code.')
        return value

    @transaction.atomic
    def create(self, validated_data):
        user = self.context['request'].user
        items_data = validated_data['items']
        referral_code_str = validated_data.get('referral_code')

        # Validate products and calculate subtotal
        order_items = []
        subtotal = Decimal('0.00')

        for item_data in items_data:
            try:
                product = Product.objects.select_for_update().get(
                    id=item_data['product_id'],
                    status='active'
                )
            except Product.DoesNotExist:
                raise serializers.ValidationError({
                    'items': f'Product not found or unavailable.'
                })

            # Check stock
            if product.quantity < item_data['quantity']:
                raise serializers.ValidationError({
                    'items': f'Insufficient stock for {product.name}.'
                })

            # Check if product is bidding-only
            if product.is_bidding_enabled:
                raise serializers.ValidationError({
                    'items': f'{product.name} is only available through bidding.'
                })

            order_items.append({
                'product': product,
                'quantity': item_data['quantity'],
                'unit_price': product.price
            })
            subtotal += product.price * item_data['quantity']

        # Calculate discount
        discount_amount = Decimal('0.00')
        referral_code = None

        if referral_code_str:
            referral_code = ReferralCode.objects.get(code=referral_code_str)
            can_apply, error = referral_code.can_apply_to_order(subtotal)
            if not can_apply:
                raise serializers.ValidationError({'referral_code': error})
            discount_amount = referral_code.calculate_discount(subtotal)

        # Get or create shipping address snapshot
        shipping_address = None
        if validated_data.get('shipping_address_id'):
            shipping_address = user.addresses.get(id=validated_data['shipping_address_id'])
            shipping_address_snapshot = {
                'address_line_1': shipping_address.address_line_1,
                'address_line_2': shipping_address.address_line_2,
                'city': shipping_address.city,
                'state': shipping_address.state,
                'postal_code': shipping_address.postal_code,
                'country': shipping_address.country,
            }
        else:
            # Use raw address fields
            shipping_address_snapshot = {
                'address_line_1': validated_data.get('shipping_address', ''),
                'address_line_2': '',
                'city': validated_data.get('city', ''),
                'state': validated_data.get('state', ''),
                'postal_code': validated_data.get('postal_code', ''),
                'country': validated_data.get('country', ''),
                'phone': validated_data.get('phone', ''),
            }

        # Create order
        order = Order.objects.create(
            user=user,
            subtotal=subtotal,
            discount_amount=discount_amount,
            total=subtotal - discount_amount,
            shipping_address=shipping_address,
            shipping_address_snapshot=shipping_address_snapshot,
            notes=validated_data.get('notes', '')
        )

        # Create order items and reduce inventory
        for item in order_items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                unit_price=item['unit_price']
            )
            # Reduce inventory
            item['product'].quantity -= item['quantity']
            item['product'].save()

        # Record referral usage
        if referral_code:
            ReferralUsage.objects.create(
                order=order,
                referral_code=referral_code,
                referral_person=referral_code.referral_person,
                customer=user,
                discount_given=discount_amount,
                order_total=order.total
            )
            # Increment usage count
            referral_code.usage_count += 1
            referral_code.save()

        return order


class DeliveryStatusUpdateSerializer(serializers.Serializer):
    """Serializer for updating delivery status."""

    delivery_status = serializers.ChoiceField(choices=Order.DeliveryStatus.choices)

    def validate_delivery_status(self, value):
        return value


class PaymentStatusUpdateSerializer(serializers.Serializer):
    """Serializer for updating payment status."""

    payment_status = serializers.ChoiceField(choices=Order.PaymentStatus.choices)

    def validate_payment_status(self, value):
        return value


class AdminOrderSerializer(serializers.ModelSerializer):
    """Serializer for admin order management."""

    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    shipping_address = UserAddressSerializer(read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    delivery_status_display = serializers.CharField(source='get_delivery_status_display', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'user', 'user_email',
            'payment_status', 'payment_status_display',
            'delivery_status', 'delivery_status_display',
            'subtotal', 'discount_amount', 'total',
            'payment_deadline', 'shipping_address', 'shipping_address_snapshot',
            'notes', 'items', 'created_at', 'updated_at'
        ]

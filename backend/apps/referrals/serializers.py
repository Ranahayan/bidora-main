from rest_framework import serializers

from .models import ReferralCode, ReferralPerson, ReferralUsage


class ReferralPersonSerializer(serializers.ModelSerializer):
    """Serializer for referral persons."""

    total_orders = serializers.ReadOnlyField()
    total_discount_given = serializers.ReadOnlyField()
    total_sales = serializers.ReadOnlyField()
    code_count = serializers.SerializerMethodField()

    class Meta:
        model = ReferralPerson
        fields = [
            'id', 'name', 'email', 'phone', 'type', 'status', 'notes',
            'total_orders', 'total_discount_given', 'total_sales',
            'code_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_code_count(self, obj):
        return obj.referral_codes.count()


class ReferralPersonCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating referral persons."""

    class Meta:
        model = ReferralPerson
        fields = ['name', 'email', 'phone', 'type', 'status', 'notes']


class ReferralCodeSerializer(serializers.ModelSerializer):
    """Serializer for referral codes."""

    referral_person_name = serializers.CharField(
        source='referral_person.name',
        read_only=True
    )
    is_valid = serializers.ReadOnlyField()
    discount_display = serializers.SerializerMethodField()

    class Meta:
        model = ReferralCode
        fields = [
            'id', 'code', 'referral_person', 'referral_person_name',
            'discount_type', 'discount_value', 'discount_display',
            'minimum_order_value', 'expiry_date', 'usage_limit',
            'usage_count', 'status', 'is_valid', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'usage_count', 'created_at', 'updated_at']

    def get_discount_display(self, obj):
        if obj.discount_type == ReferralCode.DiscountType.PERCENTAGE:
            return f'{obj.discount_value}%'
        return f'${obj.discount_value}'


class ReferralCodeCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating referral codes."""

    class Meta:
        model = ReferralCode
        fields = [
            'code', 'referral_person', 'discount_type', 'discount_value',
            'minimum_order_value', 'expiry_date', 'usage_limit', 'status'
        ]

    def validate_discount_value(self, value):
        if value <= 0:
            raise serializers.ValidationError('Discount value must be greater than 0.')
        return value

    def validate(self, attrs):
        discount_type = attrs.get('discount_type')
        discount_value = attrs.get('discount_value')

        if discount_type == ReferralCode.DiscountType.PERCENTAGE and discount_value > 100:
            raise serializers.ValidationError({
                'discount_value': 'Percentage discount cannot exceed 100%.'
            })

        return attrs


class ReferralCodeUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating referral codes."""

    class Meta:
        model = ReferralCode
        fields = [
            'discount_type', 'discount_value', 'minimum_order_value',
            'expiry_date', 'usage_limit', 'status'
        ]


class ReferralValidateSerializer(serializers.Serializer):
    """Serializer for validating a referral code."""

    code = serializers.CharField(max_length=20)
    order_total = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False
    )


class ReferralApplySerializer(serializers.Serializer):
    """Serializer for applying a referral code."""

    code = serializers.CharField(max_length=20)


class ReferralUsageSerializer(serializers.ModelSerializer):
    """Serializer for referral usage records."""

    order_number = serializers.CharField(source='order.order_number')
    customer_email = serializers.CharField(source='customer.email')
    referral_code_display = serializers.CharField(source='referral_code.code')

    class Meta:
        model = ReferralUsage
        fields = [
            'id', 'order_number', 'customer_email', 'referral_code_display',
            'discount_given', 'order_total', 'created_at'
        ]


class ReferralPersonStatsSerializer(serializers.Serializer):
    """Serializer for referral person statistics."""

    total_orders = serializers.IntegerField()
    total_discount_given = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_sales = serializers.DecimalField(max_digits=10, decimal_places=2)
    active_codes = serializers.IntegerField()
    total_codes = serializers.IntegerField()
    recent_usages = ReferralUsageSerializer(many=True)

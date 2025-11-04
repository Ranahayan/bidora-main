from rest_framework import serializers

from .models import Payment, Refund, PaymentGatewayConfig


class PaymentGatewayConfigSerializer(serializers.ModelSerializer):
    """Serializer for gateway config (public info only)."""

    class Meta:
        model = PaymentGatewayConfig
        fields = ['name', 'display_name', 'gateway_type', 'is_default']


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for payment records."""

    gateway_name = serializers.CharField(source='gateway_config.display_name', read_only=True)
    order_number = serializers.CharField(source='order.order_number', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'order', 'order_number', 'gateway_name',
            'amount', 'currency', 'status',
            'gateway_payment_id', 'error_message',
            'paid_at', 'created_at'
        ]
        read_only_fields = fields


class PaymentDetailSerializer(PaymentSerializer):
    """Detailed payment serializer with refund info."""

    refunded_amount = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )
    refundable_amount = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )
    can_refund = serializers.BooleanField(read_only=True)

    class Meta(PaymentSerializer.Meta):
        fields = PaymentSerializer.Meta.fields + [
            'refunded_amount', 'refundable_amount', 'can_refund',
            'metadata', 'gateway_response'
        ]


class RefundSerializer(serializers.ModelSerializer):
    """Serializer for refund records."""

    processed_by_email = serializers.CharField(
        source='processed_by.email', read_only=True, allow_null=True
    )

    class Meta:
        model = Refund
        fields = [
            'id', 'payment', 'amount', 'reason',
            'status', 'gateway_refund_id',
            'processed_at', 'processed_by_email', 'created_at'
        ]
        read_only_fields = fields


class InitiatePaymentSerializer(serializers.Serializer):
    """Serializer for initiating a payment."""

    order_id = serializers.UUIDField()
    gateway = serializers.CharField(required=False, allow_blank=True)
    currency = serializers.CharField(default='USD', max_length=3)

    def validate_currency(self, value):
        return value.upper()


class PaymentIntentResponseSerializer(serializers.Serializer):
    """Response serializer for payment initiation."""

    payment_id = serializers.UUIDField()
    gateway_payment_id = serializers.CharField()
    client_secret = serializers.CharField()
    status = serializers.CharField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    currency = serializers.CharField()


class RefundRequestSerializer(serializers.Serializer):
    """Serializer for refund requests."""

    payment_id = serializers.UUIDField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    reason = serializers.CharField(required=False, allow_blank=True, default='')


class ConfirmPaymentSerializer(serializers.Serializer):
    """Serializer for confirming a payment."""

    payment_id = serializers.UUIDField()

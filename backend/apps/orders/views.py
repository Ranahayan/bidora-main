from django.db import transaction
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from .models import Order, OrderItem
from .serializers import (
    AdminOrderSerializer,
    OrderCreateSerializer,
    OrderListSerializer,
    OrderSerializer,
    DeliveryStatusUpdateSerializer,
    PaymentStatusUpdateSerializer,
)


class OrderListCreateView(generics.ListCreateAPIView):
    """List user's orders or create a new order."""

    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return OrderCreateSerializer
        return OrderListSerializer

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related('items').order_by('-created_at')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()

        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED
        )


class OrderDetailView(generics.RetrieveAPIView):
    """Get order details."""

    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related('items__product', 'items')


class OrderPayView(APIView):
    """Process payment for an order."""

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):
        try:
            order = Order.objects.select_for_update().get(
                pk=pk,
                user=request.user
            )
        except Order.DoesNotExist:
            return Response(
                {'detail': 'Order not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if order.payment_status != Order.PaymentStatus.PENDING:
            return Response(
                {'detail': 'Order is not pending payment.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if order.is_payment_overdue:
            return Response(
                {'detail': 'Payment deadline has expired.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # TODO: Integrate with actual payment gateway
        # For now, just mark as paid

        order.payment_status = Order.PaymentStatus.PAID
        order.save()

        return Response({
            'detail': 'Payment successful.',
            'order': OrderSerializer(order).data
        })


class OrderCancelView(APIView):
    """Cancel an order."""

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):
        try:
            order = Order.objects.select_for_update().get(
                pk=pk,
                user=request.user
            )
        except Order.DoesNotExist:
            return Response(
                {'detail': 'Order not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if not order.can_cancel:
            return Response(
                {'detail': 'This order cannot be cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Restore inventory
        for item in order.items.all():
            item.product.quantity += item.quantity
            item.product.save()

        order.delivery_status = Order.DeliveryStatus.CANCELLED
        order.save()

        return Response({
            'detail': 'Order cancelled successfully.',
            'order': OrderSerializer(order).data
        })


# Admin Views
class AdminOrderListView(generics.ListAPIView):
    """Admin: List all orders."""

    queryset = Order.objects.all().prefetch_related(
        'items__product'
    ).select_related('user').order_by('-created_at')
    permission_classes = [IsAdmin]
    serializer_class = AdminOrderSerializer
    filterset_fields = ['payment_status', 'delivery_status', 'user']
    search_fields = ['order_number', 'user__email']


class AdminOrderDetailView(generics.RetrieveAPIView):
    """Admin: Get order details."""

    queryset = Order.objects.all().prefetch_related('items__product').select_related('user')
    permission_classes = [IsAdmin]
    serializer_class = AdminOrderSerializer


class AdminOrderStatusUpdateView(APIView):
    """Admin: Update order delivery or payment status."""

    permission_classes = [IsAdmin]

    @transaction.atomic
    def patch(self, request, pk):
        try:
            order = Order.objects.select_for_update().get(pk=pk)
        except Order.DoesNotExist:
            return Response(
                {'detail': 'Order not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        updated_fields = []

        # Handle delivery status update
        if 'delivery_status' in request.data:
            serializer = DeliveryStatusUpdateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            new_delivery_status = serializer.validated_data['delivery_status']

            # Handle inventory for cancellation
            if new_delivery_status == Order.DeliveryStatus.CANCELLED:
                for item in order.items.all():
                    item.product.quantity += item.quantity
                    item.product.save()

            order.delivery_status = new_delivery_status
            updated_fields.append(f'delivery status to {order.get_delivery_status_display()}')

        # Handle payment status update
        if 'payment_status' in request.data:
            serializer = PaymentStatusUpdateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            order.payment_status = serializer.validated_data['payment_status']
            updated_fields.append(f'payment status to {order.get_payment_status_display()}')

        if not updated_fields:
            return Response(
                {'detail': 'No status field provided.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.save()

        return Response({
            'detail': f'Order updated: {", ".join(updated_fields)}.',
            'order': AdminOrderSerializer(order).data
        })


class AdminOrderRefundView(APIView):
    """Admin: Refund an order."""

    permission_classes = [IsAdmin]

    @transaction.atomic
    def post(self, request, pk):
        try:
            order = Order.objects.select_for_update().get(pk=pk)
        except Order.DoesNotExist:
            return Response(
                {'detail': 'Order not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if order.payment_status == Order.PaymentStatus.REFUNDED:
            return Response(
                {'detail': 'Order has already been refunded.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if order.payment_status != Order.PaymentStatus.PAID:
            return Response(
                {'detail': 'Only paid orders can be refunded.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Restore inventory
        for item in order.items.all():
            item.product.quantity += item.quantity
            item.product.save()

        # TODO: Process actual refund through payment gateway

        order.payment_status = Order.PaymentStatus.REFUNDED
        order.save()

        return Response({
            'detail': 'Order refunded successfully.',
            'order': AdminOrderSerializer(order).data
        })

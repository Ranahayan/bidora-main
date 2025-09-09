from django.db import transaction
from django.db.models import Prefetch
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.products.models import ProductImage, ProductTag, Tag
from core.permissions import IsAdmin, IsNotBlockedForBidding
from .models import Bid, BiddingConfig
from .serializers import (
    BidHistorySerializer,
    BiddingConfigCreateSerializer,
    BiddingConfigListSerializer,
    BiddingConfigSerializer,
    BiddingConfigUpdateSerializer,
    InstantBuySerializer,
    PlaceBidSerializer,
    UserBidSerializer,
)
from .tasks import notify_bidding_winner, notify_outbid


class BiddingListView(generics.ListAPIView):
    """List active bidding products."""

    serializer_class = BiddingConfigListSerializer
    permission_classes = [AllowAny]
    filterset_fields = ['status']

    def get_queryset(self):
        return BiddingConfig.objects.filter(
            status__in=[BiddingConfig.Status.ACTIVE, BiddingConfig.Status.SCHEDULED],
            product__status='active'
        ).select_related('product').prefetch_related(
            'product__tags',
            Prefetch(
                'product__images',
                queryset=ProductImage.objects.filter(is_primary=True)
            )
        ).order_by('bidding_end_time')


class BiddingDetailView(generics.RetrieveAPIView):
    """Get bidding details for a product."""

    serializer_class = BiddingConfigSerializer
    permission_classes = [AllowAny]
    lookup_field = 'product_id'

    def get_queryset(self):
        return BiddingConfig.objects.select_related(
            'product', 'winner'
        ).prefetch_related(
            'product__tags',
            'product__images',
            'bids'
        )


class PlaceBidView(APIView):
    """Place a bid on a product."""

    permission_classes = [IsAuthenticated, IsNotBlockedForBidding]

    @transaction.atomic
    def post(self, request, product_id):
        try:
            bidding_config = BiddingConfig.objects.select_for_update().get(
                product_id=product_id
            )
        except BiddingConfig.DoesNotExist:
            return Response(
                {'detail': 'Bidding not found for this product.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = PlaceBidSerializer(
            data=request.data,
            context={'bidding_config': bidding_config, 'user': request.user}
        )
        serializer.is_valid(raise_exception=True)

        amount = serializer.validated_data['amount']

        # Mark previous highest bid as outbid
        previous_highest = bidding_config.current_highest_bid
        if previous_highest:
            previous_highest.status = Bid.Status.OUTBID
            previous_highest.save()
            # Notify the outbid user
            notify_outbid.delay(previous_highest.id)

        # Create new bid
        bid = Bid.objects.create(
            bidding_config=bidding_config,
            user=request.user,
            amount=amount
        )

        return Response({
            'detail': 'Bid placed successfully.',
            'bid': {
                'id': str(bid.id),
                'amount': str(bid.amount),
                'created_at': bid.created_at.isoformat()
            },
            'current_price': str(bidding_config.current_price),
            'minimum_next_bid': str(bidding_config.minimum_next_bid)
        }, status=status.HTTP_201_CREATED)


class InstantBuyView(APIView):
    """Instant buy at maximum value."""

    permission_classes = [IsAuthenticated, IsNotBlockedForBidding]

    @transaction.atomic
    def post(self, request, product_id):
        try:
            bidding_config = BiddingConfig.objects.select_for_update().get(
                product_id=product_id
            )
        except BiddingConfig.DoesNotExist:
            return Response(
                {'detail': 'Bidding not found for this product.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = InstantBuySerializer(
            data=request.data,
            context={'bidding_config': bidding_config}
        )
        serializer.is_valid(raise_exception=True)

        # Mark all previous bids as outbid
        bidding_config.bids.filter(status=Bid.Status.ACTIVE).update(
            status=Bid.Status.OUTBID
        )

        # Create instant buy bid
        bid = Bid.objects.create(
            bidding_config=bidding_config,
            user=request.user,
            amount=bidding_config.maximum_buy_value,
            is_instant_buy=True,
            status=Bid.Status.WON
        )

        # End bidding
        if bidding_config.auto_close_on_max_value:
            bidding_config.status = BiddingConfig.Status.ENDED
            bidding_config.winner = request.user
            bidding_config.winning_bid = bid
            bidding_config.save()

            # Notify winner
            notify_bidding_winner.delay(bidding_config.id)

        return Response({
            'detail': 'Instant buy successful! You won the bidding.',
            'bid': {
                'id': str(bid.id),
                'amount': str(bid.amount),
                'is_instant_buy': True
            }
        }, status=status.HTTP_201_CREATED)


class BidHistoryView(generics.ListAPIView):
    """Get bid history for a product."""

    serializer_class = BidHistorySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        product_id = self.kwargs['product_id']
        return Bid.objects.filter(
            bidding_config__product_id=product_id
        ).select_related('user').order_by('-created_at')[:50]


class UserBidsView(generics.ListAPIView):
    """Get current user's bid history."""

    serializer_class = UserBidSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Bid.objects.filter(
            user=self.request.user
        ).select_related(
            'bidding_config__product'
        ).order_by('-created_at')


# Admin Views
class AdminBiddingCreateView(generics.CreateAPIView):
    """Admin: Create bidding configuration."""

    serializer_class = BiddingConfigCreateSerializer
    permission_classes = [IsAdmin]

    def perform_create(self, serializer):
        bidding_config = serializer.save()

        # Add bidding_enabled tag to product
        bidding_tag, _ = Tag.objects.get_or_create(
            name=Tag.TagName.BIDDING_ENABLED,
            defaults={'is_system': False}
        )
        ProductTag.objects.get_or_create(
            product=bidding_config.product,
            tag=bidding_tag
        )

        # Set status based on start time
        if bidding_config.bidding_start_time <= timezone.now():
            bidding_config.status = BiddingConfig.Status.ACTIVE
            bidding_config.save()


class AdminBiddingUpdateView(generics.UpdateAPIView):
    """Admin: Update bidding configuration."""

    queryset = BiddingConfig.objects.all()
    serializer_class = BiddingConfigUpdateSerializer
    permission_classes = [IsAdmin]


class AdminBiddingEndView(APIView):
    """Admin: End bidding early."""

    permission_classes = [IsAdmin]

    @transaction.atomic
    def post(self, request, pk):
        try:
            bidding_config = BiddingConfig.objects.select_for_update().get(pk=pk)
        except BiddingConfig.DoesNotExist:
            return Response(
                {'detail': 'Bidding configuration not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if bidding_config.has_ended:
            return Response(
                {'detail': 'Bidding has already ended.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get highest bid
        highest_bid = bidding_config.current_highest_bid
        if highest_bid:
            highest_bid.status = Bid.Status.WON
            highest_bid.save()
            bidding_config.winner = highest_bid.user
            bidding_config.winning_bid = highest_bid

        bidding_config.status = BiddingConfig.Status.ENDED
        bidding_config.save()

        if bidding_config.winner:
            notify_bidding_winner.delay(bidding_config.id)

        return Response({
            'detail': 'Bidding ended successfully.',
            'winner': bidding_config.winner.email if bidding_config.winner else None
        })


class AdminBiddingCancelView(APIView):
    """Admin: Cancel bidding."""

    permission_classes = [IsAdmin]

    @transaction.atomic
    def post(self, request, pk):
        try:
            bidding_config = BiddingConfig.objects.select_for_update().get(pk=pk)
        except BiddingConfig.DoesNotExist:
            return Response(
                {'detail': 'Bidding configuration not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if bidding_config.has_ended:
            return Response(
                {'detail': 'Bidding has already ended.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Cancel all active bids
        bidding_config.bids.filter(status=Bid.Status.ACTIVE).update(
            status=Bid.Status.CANCELLED
        )

        bidding_config.status = BiddingConfig.Status.CANCELLED
        bidding_config.save()

        # Remove bidding tag from product
        ProductTag.objects.filter(
            product=bidding_config.product,
            tag__name=Tag.TagName.BIDDING_ENABLED
        ).delete()

        return Response({'detail': 'Bidding cancelled successfully.'})


class AdminBidCancelView(APIView):
    """Admin: Cancel a specific bid."""

    permission_classes = [IsAdmin]

    def delete(self, request, pk):
        try:
            bid = Bid.objects.get(pk=pk)
        except Bid.DoesNotExist:
            return Response(
                {'detail': 'Bid not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if bid.status != Bid.Status.ACTIVE:
            return Response(
                {'detail': 'Only active bids can be cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        bid.status = Bid.Status.CANCELLED
        bid.save()

        return Response({'detail': 'Bid cancelled successfully.'})

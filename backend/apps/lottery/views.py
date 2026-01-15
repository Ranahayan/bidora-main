from django.db.models import Count, Q, Sum
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from .models import Lottery, LotteryTicket
from .serializers import (
    LotteryListSerializer,
    LotteryDetailSerializer,
    LotteryTicketSerializer,
    BuyTicketsSerializer,
    AdminLotteryListSerializer,
    AdminLotteryDetailSerializer,
    AdminLotteryCreateSerializer,
    AdminLotteryUpdateSerializer,
)
from .services import LotteryService


# Public Views

class LotteryListView(generics.ListAPIView):
    """List active lotteries."""

    permission_classes = [AllowAny]
    serializer_class = LotteryListSerializer

    def get_queryset(self):
        queryset = Lottery.objects.filter(
            status=Lottery.Status.ACTIVE
        ).select_related('product')

        # Allow filtering by status for viewing completed
        status_filter = self.request.query_params.get('status')
        if status_filter == 'completed':
            queryset = Lottery.objects.filter(
                status=Lottery.Status.COMPLETED
            ).select_related('product')
        elif status_filter == 'all':
            queryset = Lottery.objects.exclude(
                status=Lottery.Status.DRAFT
            ).select_related('product')

        return queryset.order_by('-created_at')


class LotteryDetailView(generics.RetrieveAPIView):
    """Get lottery detail."""

    permission_classes = [AllowAny]
    serializer_class = LotteryDetailSerializer
    queryset = Lottery.objects.exclude(
        status=Lottery.Status.DRAFT
    ).select_related('product', 'winner')


# Authenticated User Views

class BuyTicketsView(APIView):
    """Buy tickets for a lottery."""

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            lottery = Lottery.objects.get(pk=pk)
        except Lottery.DoesNotExist:
            return Response(
                {'detail': 'Lottery not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = BuyTicketsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        quantity = serializer.validated_data['quantity']
        success, result = LotteryService.buy_tickets(lottery, request.user, quantity)

        if success:
            tickets = result
            total_cost = lottery.ticket_price * quantity
            return Response({
                'message': f'Successfully purchased {quantity} ticket(s)',
                'tickets': LotteryTicketSerializer(tickets, many=True).data,
                'total_cost': str(total_cost),
                'total_tickets': lottery.tickets.filter(user=request.user).count()
            }, status=status.HTTP_201_CREATED)
        else:
            return Response(
                {'detail': result},
                status=status.HTTP_400_BAD_REQUEST
            )


class MyTicketsView(generics.ListAPIView):
    """List user's lottery tickets."""

    permission_classes = [IsAuthenticated]
    serializer_class = LotteryTicketSerializer

    def get_queryset(self):
        return LotteryService.get_user_tickets(self.request.user)


class MyLotteryTicketsView(generics.ListAPIView):
    """List user's tickets for a specific lottery."""

    permission_classes = [IsAuthenticated]
    serializer_class = LotteryTicketSerializer

    def get_queryset(self):
        lottery_id = self.kwargs.get('pk')
        return LotteryService.get_user_tickets(
            self.request.user
        ).filter(lottery_id=lottery_id)


# Admin Views

class AdminLotteryListView(generics.ListAPIView):
    """Admin: List all lotteries."""

    permission_classes = [IsAdmin]
    serializer_class = AdminLotteryListSerializer

    def get_queryset(self):
        queryset = Lottery.objects.select_related('product', 'winner')

        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # Search
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(product__name__icontains=search)
            )

        return queryset.order_by('-created_at')


class AdminLotteryCreateView(generics.CreateAPIView):
    """Admin: Create a lottery."""

    permission_classes = [IsAdmin]
    serializer_class = AdminLotteryCreateSerializer


class AdminLotteryDetailView(generics.RetrieveUpdateAPIView):
    """Admin: Get/Update lottery detail."""

    permission_classes = [IsAdmin]
    queryset = Lottery.objects.select_related('product', 'winner', 'winning_ticket')

    def get_serializer_class(self):
        if self.request.method in ['PATCH', 'PUT']:
            return AdminLotteryUpdateSerializer
        return AdminLotteryDetailSerializer


class AdminLotteryActivateView(APIView):
    """Admin: Activate a draft lottery."""

    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            lottery = Lottery.objects.get(pk=pk)
        except Lottery.DoesNotExist:
            return Response(
                {'detail': 'Lottery not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        success, message = LotteryService.activate_lottery(lottery)

        if success:
            return Response({'detail': message})
        return Response(
            {'detail': message},
            status=status.HTTP_400_BAD_REQUEST
        )


class AdminLotteryDrawView(APIView):
    """Admin: Manually trigger lottery draw."""

    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            lottery = Lottery.objects.get(pk=pk)
        except Lottery.DoesNotExist:
            return Response(
                {'detail': 'Lottery not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        success, result = LotteryService.conduct_draw(lottery)

        if success:
            winning_ticket = result
            return Response({
                'detail': 'Draw completed successfully',
                'winner': {
                    'email': winning_ticket.user.email,
                    'ticket_number': winning_ticket.ticket_number
                }
            })
        return Response(
            {'detail': result},
            status=status.HTTP_400_BAD_REQUEST
        )


class AdminLotteryCancelView(APIView):
    """Admin: Cancel a lottery."""

    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            lottery = Lottery.objects.get(pk=pk)
        except Lottery.DoesNotExist:
            return Response(
                {'detail': 'Lottery not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        reason = request.data.get('reason', '')
        success, message = LotteryService.cancel_lottery(lottery, reason)

        if success:
            return Response({'detail': message})
        return Response(
            {'detail': message},
            status=status.HTTP_400_BAD_REQUEST
        )


class AdminLotteryStatsView(APIView):
    """Admin: Get overall lottery statistics."""

    permission_classes = [IsAdmin]

    def get(self, request):
        stats = Lottery.objects.aggregate(
            total_lotteries=Count('id'),
            active_lotteries=Count('id', filter=Q(status='active')),
            completed_lotteries=Count('id', filter=Q(status='completed')),
            total_tickets_sold=Sum('total_tickets_sold'),
            total_revenue=Sum('total_revenue'),
        )

        # Recent winners
        recent_winners = Lottery.objects.filter(
            status='completed',
            winner__isnull=False
        ).select_related('winner', 'product').order_by('-draw_time')[:5]

        stats['recent_winners'] = [
            {
                'lottery_id': str(w.id),
                'lottery_title': w.title,
                'product_name': w.product.name,
                'winner_email': w.winner.email,
                'draw_time': w.draw_time,
            }
            for w in recent_winners
        ]

        return Response(stats)


class AdminLotteryParticipantsView(APIView):
    """Admin: Get participants for a lottery with aggregated ticket data."""

    permission_classes = [IsAdmin]

    def get(self, request, pk):
        try:
            lottery = Lottery.objects.get(pk=pk)
        except Lottery.DoesNotExist:
            return Response(
                {'detail': 'Lottery not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Get aggregated participant data
        participants = LotteryTicket.objects.filter(
            lottery=lottery
        ).values(
            'user__id', 'user__email', 'user__first_name', 'user__last_name'
        ).annotate(
            ticket_count=Count('id'),
            total_spent=Sum('purchase_price')
        ).order_by('-ticket_count')

        # Check if any user is a winner
        winner_id = str(lottery.winner_id) if lottery.winner_id else None

        results = [
            {
                'user_id': str(p['user__id']),
                'user_email': p['user__email'],
                'user_name': f"{p['user__first_name'] or ''} {p['user__last_name'] or ''}".strip() or p['user__email'],
                'ticket_count': p['ticket_count'],
                'total_spent': str(p['total_spent']),
                'is_winner': str(p['user__id']) == winner_id
            }
            for p in participants
        ]

        return Response({'results': results})

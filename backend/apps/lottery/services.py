import random
import logging
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.users.models import WalletTransaction
from .models import Lottery, LotteryTicket

logger = logging.getLogger(__name__)


class LotteryService:
    """Service class for lottery operations."""

    @staticmethod
    @transaction.atomic
    def buy_tickets(lottery, user, quantity):
        """
        Buy tickets for a lottery using wallet balance.

        Args:
            lottery: Lottery instance
            user: User buying tickets
            quantity: Number of tickets to buy

        Returns:
            tuple: (success, tickets_or_error_message)
        """
        # Check if can buy
        can_buy, error = lottery.can_buy_tickets(user, quantity)
        if not can_buy:
            return False, error

        # Calculate total cost
        total_cost = lottery.ticket_price * quantity

        # Check wallet balance
        if user.wallet_balance < total_cost:
            return False, f'Insufficient wallet balance. Required: Rs. {total_cost}, Available: Rs. {user.wallet_balance}'

        # Deduct from wallet
        user.wallet_balance -= total_cost
        user.save(update_fields=['wallet_balance'])

        # Create wallet transaction record
        WalletTransaction.objects.create(
            user=user,
            transaction_type=WalletTransaction.TransactionType.PURCHASE,
            amount=-total_cost,
            balance_after=user.wallet_balance,
            description=f'Lottery tickets: {lottery.title} x {quantity}',
            reference_id=str(lottery.id)
        )

        # Create tickets
        tickets = []
        for _ in range(quantity):
            ticket = LotteryTicket.objects.create(
                lottery=lottery,
                user=user,
                purchase_price=lottery.ticket_price
            )
            tickets.append(ticket)

        # Update lottery stats
        lottery.update_stats()

        logger.info(
            f'User {user.email} bought {quantity} tickets for lottery {lottery.id}, '
            f'deducted Rs. {total_cost} from wallet'
        )

        return True, tickets

    @staticmethod
    @transaction.atomic
    def conduct_draw(lottery):
        """
        Conduct lottery draw and select winner.

        Args:
            lottery: Lottery instance

        Returns:
            tuple: (success, winner_ticket_or_error_message)
        """
        if lottery.status != Lottery.Status.ACTIVE:
            return False, 'Lottery is not active'

        if lottery.total_tickets_sold < lottery.min_tickets_to_draw:
            # Cancel lottery if minimum tickets not met
            LotteryService.cancel_lottery(lottery, reason='Minimum tickets not reached')
            return False, 'Lottery cancelled - minimum tickets not reached'

        # Get all tickets
        tickets = list(lottery.tickets.all())

        if not tickets:
            return False, 'No tickets sold'

        # Random selection - each ticket has equal chance
        winning_ticket = random.choice(tickets)

        # Update lottery
        lottery.winner = winning_ticket.user
        lottery.winning_ticket = winning_ticket
        lottery.status = Lottery.Status.COMPLETED
        lottery.draw_time = timezone.now()
        lottery.save()

        # Mark winning ticket
        winning_ticket.is_winner = True
        winning_ticket.save()

        logger.info(
            f'Lottery {lottery.id} draw completed. '
            f'Winner: {winning_ticket.user.email}, '
            f'Ticket: {winning_ticket.ticket_number}'
        )

        # TODO: Send notification to winner
        # notify_lottery_winner(lottery, winning_ticket)

        return True, winning_ticket

    @staticmethod
    @transaction.atomic
    def cancel_lottery(lottery, reason=''):
        """
        Cancel a lottery.

        Args:
            lottery: Lottery instance
            reason: Cancellation reason

        Returns:
            tuple: (success, message)
        """
        if lottery.status == Lottery.Status.COMPLETED:
            return False, 'Cannot cancel completed lottery'

        if lottery.status == Lottery.Status.CANCELLED:
            return False, 'Lottery already cancelled'

        lottery.status = Lottery.Status.CANCELLED
        lottery.cancellation_reason = reason
        lottery.save()

        logger.info(f'Lottery {lottery.id} cancelled. Reason: {reason}')

        # TODO: Process refunds if needed
        # refund_lottery_tickets(lottery)

        return True, 'Lottery cancelled successfully'

    @staticmethod
    def activate_lottery(lottery):
        """
        Activate a draft lottery.

        Args:
            lottery: Lottery instance

        Returns:
            tuple: (success, message)
        """
        if lottery.status != Lottery.Status.DRAFT:
            return False, 'Only draft lotteries can be activated'

        now = timezone.now()
        if lottery.end_time <= now:
            return False, 'Cannot activate lottery with past end time'

        lottery.status = Lottery.Status.ACTIVE
        lottery.save()

        logger.info(f'Lottery {lottery.id} activated')

        return True, 'Lottery activated successfully'

    @staticmethod
    def get_user_tickets(user, lottery=None):
        """
        Get user's lottery tickets.

        Args:
            user: User instance
            lottery: Optional specific lottery

        Returns:
            QuerySet of LotteryTicket
        """
        queryset = LotteryTicket.objects.filter(user=user)
        if lottery:
            queryset = queryset.filter(lottery=lottery)
        return queryset.select_related('lottery', 'lottery__product')

    @staticmethod
    def check_and_draw_expired_lotteries():
        """
        Check for lotteries that have ended and need drawing.
        Called by Celery periodic task.

        Returns:
            list: List of processed lottery IDs
        """
        now = timezone.now()
        expired_lotteries = Lottery.objects.filter(
            status=Lottery.Status.ACTIVE,
            end_time__lte=now
        )

        processed = []
        for lottery in expired_lotteries:
            try:
                success, result = LotteryService.conduct_draw(lottery)
                processed.append({
                    'lottery_id': str(lottery.id),
                    'success': success,
                    'result': str(result) if not success else result.ticket_number
                })
            except Exception as e:
                logger.error(f'Error drawing lottery {lottery.id}: {e}')
                processed.append({
                    'lottery_id': str(lottery.id),
                    'success': False,
                    'result': str(e)
                })

        return processed

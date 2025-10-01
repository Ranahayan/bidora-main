from celery import shared_task
from django.utils import timezone


@shared_task
def close_ended_biddings():
    """Close biddings that have reached their end time."""
    from .models import Bid, BiddingConfig

    ended_biddings = BiddingConfig.objects.filter(
        status=BiddingConfig.Status.ACTIVE,
        bidding_end_time__lte=timezone.now()
    )

    for bidding_config in ended_biddings:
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


@shared_task
def activate_scheduled_biddings():
    """Activate biddings that have reached their start time."""
    from .models import BiddingConfig

    scheduled_biddings = BiddingConfig.objects.filter(
        status=BiddingConfig.Status.SCHEDULED,
        bidding_start_time__lte=timezone.now()
    )

    scheduled_biddings.update(status=BiddingConfig.Status.ACTIVE)


@shared_task
def notify_bidding_winner(bidding_config_id):
    """Send notification to the winning bidder."""
    from .models import BiddingConfig

    try:
        bidding_config = BiddingConfig.objects.select_related(
            'product', 'winner', 'winning_bid'
        ).get(id=bidding_config_id)

        if bidding_config.winner:
            # TODO: Send email notification
            # send_winner_email(
            #     user=bidding_config.winner,
            #     product=bidding_config.product,
            #     amount=bidding_config.winning_bid.amount
            # )
            pass
    except BiddingConfig.DoesNotExist:
        pass


@shared_task
def notify_outbid(bid_id):
    """Send notification to user who was outbid."""
    from .models import Bid

    try:
        bid = Bid.objects.select_related('user', 'bidding_config__product').get(id=bid_id)

        # TODO: Send email notification
        # send_outbid_email(
        #     user=bid.user,
        #     product=bid.bidding_config.product,
        #     amount=bid.amount
        # )
        pass
    except Bid.DoesNotExist:
        pass


@shared_task
def check_payment_deadline():
    """Check for expired payment deadlines on won biddings."""
    from apps.orders.models import Order

    # Find orders from bidding wins that haven't been paid
    expired_orders = Order.objects.filter(
        payment_status=Order.PaymentStatus.PENDING,
        payment_deadline__lt=timezone.now()
    )

    for order in expired_orders:
        # TODO: Handle expired payment
        # - Cancel order
        # - Optionally offer to next highest bidder
        pass

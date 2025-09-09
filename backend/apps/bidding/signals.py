from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Bid, BiddingConfig


@receiver(post_save, sender=Bid)
def bid_post_save(sender, instance, created, **kwargs):
    """Handle bid creation - can be used for real-time notifications."""
    if created:
        # This is where you would trigger WebSocket notifications
        # The actual WebSocket sending is handled in consumers.py
        pass

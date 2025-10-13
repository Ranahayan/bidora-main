from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order


@receiver(post_save, sender=Order)
def order_post_save(sender, instance, created, **kwargs):
    """Handle order creation and updates."""
    if created:
        # Log order creation
        # Send confirmation email
        pass

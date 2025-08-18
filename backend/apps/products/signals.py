from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import Product, ProductTag, Tag


@receiver(post_save, sender=Product)
def update_sold_out_tag(sender, instance, **kwargs):
    """Automatically manage sold_out tag based on quantity."""
    sold_out_tag, _ = Tag.objects.get_or_create(
        name=Tag.TagName.SOLD_OUT,
        defaults={'is_system': True}
    )

    if instance.quantity == 0:
        # Add sold_out tag
        ProductTag.objects.get_or_create(product=instance, tag=sold_out_tag)
    else:
        # Remove sold_out tag
        ProductTag.objects.filter(product=instance, tag=sold_out_tag).delete()

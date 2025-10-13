from decimal import Decimal
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.bidding.models import Bid, BiddingConfig
from apps.referrals.models import ReferralCode, ReferralUsage
from .models import Order, OrderItem


class OrderService:
    """Service class for order-related operations."""

    @staticmethod
    @transaction.atomic
    def create_bidding_order(bidding_config: BiddingConfig, winning_bid: Bid, shipping_address):
        """Create an order from a won bidding."""
        user = winning_bid.user
        product = bidding_config.product

        # Create order
        order = Order.objects.create(
            user=user,
            subtotal=winning_bid.amount,
            total=winning_bid.amount,
            shipping_address=shipping_address,
            shipping_address_snapshot={
                'address_line_1': shipping_address.address_line_1,
                'address_line_2': shipping_address.address_line_2,
                'city': shipping_address.city,
                'state': shipping_address.state,
                'postal_code': shipping_address.postal_code,
                'country': shipping_address.country,
            },
            payment_deadline=timezone.now() + timedelta(hours=settings.PAYMENT_DEADLINE_HOURS)
        )

        # Create order item
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=1,
            unit_price=winning_bid.amount,
            is_bidding_item=True,
            bid=winning_bid
        )

        # Reduce inventory
        product.quantity -= 1
        product.save()

        return order

    @staticmethod
    @transaction.atomic
    def apply_referral_to_bidding_order(order: Order, referral_code_str: str):
        """Apply referral discount to a bidding order after winning."""
        if not referral_code_str:
            return order

        try:
            referral_code = ReferralCode.objects.get(code=referral_code_str.upper())
        except ReferralCode.DoesNotExist:
            return order

        if not referral_code.is_valid:
            return order

        can_apply, _ = referral_code.can_apply_to_order(order.subtotal)
        if not can_apply:
            return order

        discount_amount = referral_code.calculate_discount(order.subtotal)

        order.discount_amount = discount_amount
        order.total = order.subtotal - discount_amount
        order.save()

        # Record referral usage
        ReferralUsage.objects.create(
            order=order,
            referral_code=referral_code,
            referral_person=referral_code.referral_person,
            customer=order.user,
            discount_given=discount_amount,
            order_total=order.total
        )

        # Increment usage count
        referral_code.usage_count += 1
        referral_code.save()

        return order

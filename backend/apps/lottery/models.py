import random
import string
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseModel


class Lottery(BaseModel):
    """Lottery for a product where users can buy tickets."""

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        ACTIVE = 'active', 'Active'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='lotteries'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    ticket_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Price per ticket in PKR'
    )
    max_tickets = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Maximum tickets that can be sold (optional)'
    )
    max_tickets_per_user = models.PositiveIntegerField(
        default=100,
        help_text='Maximum tickets a single user can buy'
    )
    min_tickets_to_draw = models.PositiveIntegerField(
        default=1,
        help_text='Minimum tickets needed to conduct draw'
    )

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    draw_time = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the draw was conducted'
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )
    cancellation_reason = models.TextField(
        blank=True,
        help_text='Reason for cancellation if cancelled'
    )

    winner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='won_lotteries'
    )
    winning_ticket = models.ForeignKey(
        'LotteryTicket',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='won_lottery'
    )

    # Stats (denormalized for performance)
    total_tickets_sold = models.PositiveIntegerField(default=0)
    total_revenue = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )
    total_participants = models.PositiveIntegerField(default=0)

    # Visibility settings
    show_stats = models.BooleanField(
        default=True,
        help_text='Show tickets sold, participants, and availability to users'
    )

    class Meta:
        db_table = 'lotteries'
        verbose_name = 'Lottery'
        verbose_name_plural = 'Lotteries'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.product.name}'

    @property
    def is_active(self):
        """Check if lottery is currently active and accepting tickets."""
        now = timezone.now()
        return (
            self.status == self.Status.ACTIVE and
            self.start_time <= now < self.end_time
        )

    @property
    def is_ended(self):
        """Check if lottery end time has passed."""
        return timezone.now() >= self.end_time

    @property
    def time_remaining(self):
        """Get time remaining until draw."""
        if self.is_ended:
            return None
        return self.end_time - timezone.now()

    @property
    def tickets_available(self):
        """Get number of tickets still available."""
        if self.max_tickets:
            return max(0, self.max_tickets - self.total_tickets_sold)
        return None  # Unlimited

    def can_buy_tickets(self, user, quantity):
        """Check if user can buy specified quantity of tickets."""
        if not self.is_active:
            return False, 'Lottery is not active'

        if self.max_tickets and self.total_tickets_sold + quantity > self.max_tickets:
            return False, 'Not enough tickets available'

        user_tickets = self.tickets.filter(user=user).count()
        if user_tickets + quantity > self.max_tickets_per_user:
            return False, f'Maximum {self.max_tickets_per_user} tickets per user'

        return True, None

    def update_stats(self):
        """Update denormalized statistics."""
        tickets = self.tickets.all()
        self.total_tickets_sold = tickets.count()
        self.total_revenue = tickets.aggregate(
            total=models.Sum('purchase_price')
        )['total'] or Decimal('0.00')
        self.total_participants = tickets.values('user').distinct().count()
        self.save(update_fields=['total_tickets_sold', 'total_revenue', 'total_participants'])


class LotteryTicket(BaseModel):
    """Individual ticket purchased for a lottery."""

    lottery = models.ForeignKey(
        Lottery,
        on_delete=models.CASCADE,
        related_name='tickets'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='lottery_tickets'
    )
    ticket_number = models.CharField(
        max_length=20,
        unique=True,
        help_text='Unique ticket identifier'
    )
    purchase_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Price paid for this ticket'
    )
    is_winner = models.BooleanField(default=False)

    class Meta:
        db_table = 'lottery_tickets'
        verbose_name = 'Lottery Ticket'
        verbose_name_plural = 'Lottery Tickets'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.ticket_number} - {self.user.email}'

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            self.ticket_number = self.generate_ticket_number()
        super().save(*args, **kwargs)

    def generate_ticket_number(self):
        """Generate unique ticket number."""
        prefix = 'TKT'
        random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        return f'{prefix}-{random_part}'

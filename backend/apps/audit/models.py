import uuid

from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    """Audit log for tracking all system actions."""

    class Action(models.TextChoices):
        CREATE = 'create', 'Create'
        UPDATE = 'update', 'Update'
        DELETE = 'delete', 'Delete'
        STATUS_CHANGE = 'status_change', 'Status Change'
        BID_PLACED = 'bid_placed', 'Bid Placed'
        BID_CANCELLED = 'bid_cancelled', 'Bid Cancelled'
        ORDER_CREATED = 'order_created', 'Order Created'
        ORDER_PAID = 'order_paid', 'Order Paid'
        ORDER_CANCELLED = 'order_cancelled', 'Order Cancelled'
        REFUND = 'refund', 'Refund'
        ADMIN_OVERRIDE = 'admin_override', 'Admin Override'
        LOGIN = 'login', 'Login'
        LOGOUT = 'logout', 'Logout'
        PASSWORD_CHANGE = 'password_change', 'Password Change'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs'
    )
    action = models.CharField(max_length=30, choices=Action.choices)
    entity_type = models.CharField(
        max_length=50,
        help_text='Type of entity (product, category, order, etc.)'
    )
    entity_id = models.UUIDField(
        null=True,
        blank=True,
        help_text='ID of the affected entity'
    )
    old_values = models.JSONField(
        null=True,
        blank=True,
        help_text='Previous state of the entity'
    )
    new_values = models.JSONField(
        null=True,
        blank=True,
        help_text='New state of the entity'
    )
    description = models.TextField(
        blank=True,
        help_text='Human-readable description of the action'
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'audit_logs'
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['entity_type', 'entity_id']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['action', '-created_at']),
        ]

    def __str__(self):
        return f'{self.action} - {self.entity_type} - {self.created_at}'


def create_audit_log(
    action: str,
    entity_type: str,
    entity_id: uuid.UUID = None,
    user=None,
    old_values: dict = None,
    new_values: dict = None,
    description: str = '',
    request=None
):
    """Helper function to create audit log entries."""
    from core.utils import get_client_ip

    ip_address = None
    user_agent = ''

    if request:
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]
        if not user and request.user.is_authenticated:
            user = request.user

    return AuditLog.objects.create(
        user=user,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        old_values=old_values,
        new_values=new_values,
        description=description,
        ip_address=ip_address,
        user_agent=user_agent
    )

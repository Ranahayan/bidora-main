from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for audit logs."""

    user_email = serializers.CharField(source='user.email', read_only=True, default=None)
    action_display = serializers.CharField(source='get_action_display', read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_email', 'action', 'action_display',
            'entity_type', 'entity_id', 'old_values', 'new_values',
            'description', 'ip_address', 'user_agent', 'created_at'
        ]

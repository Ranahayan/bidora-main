from rest_framework import generics

from core.permissions import IsAdmin
from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogListView(generics.ListAPIView):
    """Admin: List all audit logs."""

    queryset = AuditLog.objects.select_related('user').order_by('-created_at')
    permission_classes = [IsAdmin]
    serializer_class = AuditLogSerializer
    filterset_fields = ['action', 'entity_type', 'user']
    search_fields = ['description', 'entity_type']


class AuditLogEntityHistoryView(generics.ListAPIView):
    """Admin: Get audit history for a specific entity."""

    permission_classes = [IsAdmin]
    serializer_class = AuditLogSerializer

    def get_queryset(self):
        entity_type = self.kwargs['entity_type']
        entity_id = self.kwargs['entity_id']

        return AuditLog.objects.filter(
            entity_type=entity_type,
            entity_id=entity_id
        ).select_related('user').order_by('-created_at')

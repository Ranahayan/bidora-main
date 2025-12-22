from .models import AuditLog, create_audit_log


class AuditableMixin:
    """Mixin for views to automatically create audit logs."""

    audit_entity_type = None  # Override in view

    def get_audit_entity_type(self):
        return self.audit_entity_type or self.queryset.model.__name__.lower()

    def perform_create(self, serializer):
        instance = serializer.save()
        create_audit_log(
            action=AuditLog.Action.CREATE,
            entity_type=self.get_audit_entity_type(),
            entity_id=instance.id,
            new_values=serializer.data,
            description=f'Created {self.get_audit_entity_type()}',
            request=self.request
        )
        return instance

    def perform_update(self, serializer):
        old_values = self.get_serializer(self.get_object()).data
        instance = serializer.save()
        create_audit_log(
            action=AuditLog.Action.UPDATE,
            entity_type=self.get_audit_entity_type(),
            entity_id=instance.id,
            old_values=old_values,
            new_values=serializer.data,
            description=f'Updated {self.get_audit_entity_type()}',
            request=self.request
        )
        return instance

    def perform_destroy(self, instance):
        old_values = self.get_serializer(instance).data
        entity_id = instance.id
        instance.delete()
        create_audit_log(
            action=AuditLog.Action.DELETE,
            entity_type=self.get_audit_entity_type(),
            entity_id=entity_id,
            old_values=old_values,
            description=f'Deleted {self.get_audit_entity_type()}',
            request=self.request
        )

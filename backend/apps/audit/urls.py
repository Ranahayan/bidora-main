from django.urls import path

from .views import AuditLogEntityHistoryView, AuditLogListView

urlpatterns = [
    path('audit-logs/', AuditLogListView.as_view(), name='audit_log_list'),
    path('audit-logs/<str:entity_type>/<uuid:entity_id>/', AuditLogEntityHistoryView.as_view(), name='audit_log_entity_history'),
]

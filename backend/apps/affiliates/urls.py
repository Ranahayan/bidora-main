from django.urls import path

from .views import (
    AffiliateApplyView,
    AffiliateStatusCheckView,
    AdminAffiliateListView,
    AdminAffiliateDetailView,
    AdminAffiliateReviewView,
    AdminAffiliateStatsView,
)

app_name = 'affiliates'

urlpatterns = [
    # Public endpoints
    path('apply/', AffiliateApplyView.as_view(), name='apply'),
    path('status/', AffiliateStatusCheckView.as_view(), name='status'),

    # Admin endpoints
    path('admin/', AdminAffiliateListView.as_view(), name='admin_list'),
    path('admin/stats/', AdminAffiliateStatsView.as_view(), name='admin_stats'),
    path('admin/<uuid:pk>/', AdminAffiliateDetailView.as_view(), name='admin_detail'),
    path('admin/<uuid:pk>/review/', AdminAffiliateReviewView.as_view(), name='admin_review'),
]

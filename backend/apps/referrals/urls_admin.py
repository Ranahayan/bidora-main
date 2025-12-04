from django.urls import path

from .views import (
    AdminReferralCodeDetailView,
    AdminReferralCodeListCreateView,
    AdminReferralCodeUsageView,
    AdminReferralPersonDetailView,
    AdminReferralPersonListCreateView,
    AdminReferralPersonStatsView,
)

urlpatterns = [
    path('referral-persons/', AdminReferralPersonListCreateView.as_view(), name='admin_referral_person_list'),
    path('referral-persons/<uuid:pk>/', AdminReferralPersonDetailView.as_view(), name='admin_referral_person_detail'),
    path('referral-persons/<uuid:pk>/stats/', AdminReferralPersonStatsView.as_view(), name='admin_referral_person_stats'),
    path('referral-codes/', AdminReferralCodeListCreateView.as_view(), name='admin_referral_code_list'),
    path('referral-codes/<uuid:pk>/', AdminReferralCodeDetailView.as_view(), name='admin_referral_code_detail'),
    path('referral-codes/<uuid:pk>/usage/', AdminReferralCodeUsageView.as_view(), name='admin_referral_code_usage'),
]

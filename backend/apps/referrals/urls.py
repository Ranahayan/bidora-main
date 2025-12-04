from django.urls import path

from .views import ReferralApplyView, ReferralValidateView

urlpatterns = [
    path('validate/<str:code>/', ReferralValidateView.as_view(), name='referral_validate'),
    path('apply/', ReferralApplyView.as_view(), name='referral_apply'),
]

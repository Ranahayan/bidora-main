from django.urls import path

from .views import (
    AdminBidCancelView,
    AdminBiddingCancelView,
    AdminBiddingCreateView,
    AdminBiddingEndView,
    AdminBiddingUpdateView,
)

urlpatterns = [
    path('bidding/', AdminBiddingCreateView.as_view(), name='admin_bidding_create'),
    path('bidding/<uuid:pk>/', AdminBiddingUpdateView.as_view(), name='admin_bidding_update'),
    path('bidding/<uuid:pk>/end/', AdminBiddingEndView.as_view(), name='admin_bidding_end'),
    path('bidding/<uuid:pk>/cancel/', AdminBiddingCancelView.as_view(), name='admin_bidding_cancel'),
    path('bids/<uuid:pk>/', AdminBidCancelView.as_view(), name='admin_bid_cancel'),
]

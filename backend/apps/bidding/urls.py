from django.urls import path

from .views import (
    BidHistoryView,
    BiddingDetailView,
    BiddingListView,
    InstantBuyView,
    PlaceBidView,
    UserBidsView,
)

urlpatterns = [
    path('', BiddingListView.as_view(), name='bidding_list'),
    path('my-bids/', UserBidsView.as_view(), name='user_bids'),
    path('<uuid:product_id>/', BiddingDetailView.as_view(), name='bidding_detail'),
    path('<uuid:product_id>/bid/', PlaceBidView.as_view(), name='place_bid'),
    path('<uuid:product_id>/instant-buy/', InstantBuyView.as_view(), name='instant_buy'),
    path('<uuid:product_id>/history/', BidHistoryView.as_view(), name='bid_history'),
]

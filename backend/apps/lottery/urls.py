from django.urls import path

from .views import (
    LotteryListView,
    LotteryDetailView,
    BuyTicketsView,
    MyTicketsView,
    MyLotteryTicketsView,
)

app_name = 'lottery'

urlpatterns = [
    # Public
    path('', LotteryListView.as_view(), name='list'),
    path('<uuid:pk>/', LotteryDetailView.as_view(), name='detail'),

    # Authenticated
    path('<uuid:pk>/buy/', BuyTicketsView.as_view(), name='buy_tickets'),
    path('my-tickets/', MyTicketsView.as_view(), name='my_tickets'),
    path('<uuid:pk>/my-tickets/', MyLotteryTicketsView.as_view(), name='my_lottery_tickets'),
]

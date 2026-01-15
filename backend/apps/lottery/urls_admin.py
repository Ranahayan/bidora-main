from django.urls import path

from .views import (
    AdminLotteryListView,
    AdminLotteryCreateView,
    AdminLotteryDetailView,
    AdminLotteryActivateView,
    AdminLotteryDrawView,
    AdminLotteryCancelView,
    AdminLotteryStatsView,
    AdminLotteryParticipantsView,
)

app_name = 'lottery_admin'

urlpatterns = [
    path('lottery/', AdminLotteryListView.as_view(), name='list'),
    path('lottery/create/', AdminLotteryCreateView.as_view(), name='create'),
    path('lottery/stats/', AdminLotteryStatsView.as_view(), name='stats'),
    path('lottery/<uuid:pk>/', AdminLotteryDetailView.as_view(), name='detail'),
    path('lottery/<uuid:pk>/activate/', AdminLotteryActivateView.as_view(), name='activate'),
    path('lottery/<uuid:pk>/draw/', AdminLotteryDrawView.as_view(), name='draw'),
    path('lottery/<uuid:pk>/cancel/', AdminLotteryCancelView.as_view(), name='cancel'),
    path('lottery/<uuid:pk>/participants/', AdminLotteryParticipantsView.as_view(), name='participants'),
]

from django.urls import path

from .views import (
    AdminUserBlockView,
    AdminUserDetailView,
    AdminUserListView,
    AdminUserUnblockView,
    AdminWalletTopupView,
)

urlpatterns = [
    path('users/', AdminUserListView.as_view(), name='admin_user_list'),
    path('users/<uuid:pk>/', AdminUserDetailView.as_view(), name='admin_user_detail'),
    path('users/<uuid:pk>/block/', AdminUserBlockView.as_view(), name='admin_user_block'),
    path('users/<uuid:pk>/unblock/', AdminUserUnblockView.as_view(), name='admin_user_unblock'),
    path('users/<uuid:pk>/wallet/topup/', AdminWalletTopupView.as_view(), name='admin_wallet_topup'),
]

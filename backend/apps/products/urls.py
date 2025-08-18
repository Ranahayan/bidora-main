from django.urls import path

from .views import (
    BiddingProductsView,
    PremiumProductsView,
    ProductDetailView,
    ProductImageDetailView,
    ProductImageUploadView,
    ProductInventoryView,
    ProductListCreateView,
    ProductTagView,
)

urlpatterns = [
    path('', ProductListCreateView.as_view(), name='product_list'),
    path('premium/', PremiumProductsView.as_view(), name='premium_products'),
    path('bidding/', BiddingProductsView.as_view(), name='bidding_products'),
    path('<uuid:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('<uuid:pk>/images/', ProductImageUploadView.as_view(), name='product_image_upload'),
    path('<uuid:product_pk>/images/<uuid:pk>/', ProductImageDetailView.as_view(), name='product_image_detail'),
    path('<uuid:pk>/inventory/', ProductInventoryView.as_view(), name='product_inventory'),
    path('<uuid:pk>/tags/', ProductTagView.as_view(), name='product_tag_add'),
    path('<uuid:pk>/tags/<uuid:tag_pk>/', ProductTagView.as_view(), name='product_tag_remove'),
]

from django.urls import path

from .views import (
    SubCategoryDetailView,
    SubCategoryListCreateView,
)

urlpatterns = [
    path('', SubCategoryListCreateView.as_view(), name='subcategory_list'),
    path('<uuid:pk>/', SubCategoryDetailView.as_view(), name='subcategory_detail'),
]

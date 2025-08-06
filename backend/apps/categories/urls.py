from django.urls import path

from .views import (
    CategoryDetailView,
    CategoryListCreateView,
    CategorySubcategoriesView,
)

urlpatterns = [
    path('', CategoryListCreateView.as_view(), name='category_list'),
    path('<uuid:pk>/', CategoryDetailView.as_view(), name='category_detail'),
    path('<uuid:pk>/subcategories/', CategorySubcategoriesView.as_view(), name='category_subcategories'),
]

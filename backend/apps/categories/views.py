from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from core.permissions import IsAdmin
from .models import Category, SubCategory
from .serializers import (
    CategoryCreateUpdateSerializer,
    CategorySerializer,
    SubCategoryCreateUpdateSerializer,
    SubCategorySerializer,
)


class CategoryListCreateView(generics.ListCreateAPIView):
    """List all categories or create a new one."""

    queryset = Category.objects.all()
    filterset_fields = ['status']
    search_fields = ['name']

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CategoryCreateUpdateSerializer
        return CategorySerializer

    def get_queryset(self):
        queryset = Category.objects.prefetch_related('subcategories')
        # Non-admin users only see active categories
        if not self.request.user.is_authenticated or self.request.user.role != 'admin':
            queryset = queryset.filter(status='active')
        return queryset


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a category."""

    queryset = Category.objects.prefetch_related('subcategories')
    lookup_field = 'pk'

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.request.method in ['PATCH', 'PUT']:
            return CategoryCreateUpdateSerializer
        return CategorySerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Check if category has products
        if instance.products.exists():
            return Response(
                {'detail': 'Cannot delete category with associated products.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)


class CategorySubcategoriesView(generics.ListAPIView):
    """List subcategories for a specific category."""

    serializer_class = SubCategorySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        category_id = self.kwargs['pk']
        queryset = SubCategory.objects.filter(category_id=category_id)
        if not self.request.user.is_authenticated or self.request.user.role != 'admin':
            queryset = queryset.filter(status='active', category__status='active')
        return queryset


class SubCategoryListCreateView(generics.ListCreateAPIView):
    """List all subcategories or create a new one."""

    queryset = SubCategory.objects.select_related('category')
    filterset_fields = ['status', 'category']
    search_fields = ['name']

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SubCategoryCreateUpdateSerializer
        return SubCategorySerializer

    def get_queryset(self):
        queryset = SubCategory.objects.select_related('category')
        if not self.request.user.is_authenticated or self.request.user.role != 'admin':
            queryset = queryset.filter(status='active', category__status='active')
        return queryset


class SubCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a subcategory."""

    queryset = SubCategory.objects.select_related('category')
    lookup_field = 'pk'

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.request.method in ['PATCH', 'PUT']:
            return SubCategoryCreateUpdateSerializer
        return SubCategorySerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Check if subcategory has products
        if instance.products.exists():
            return Response(
                {'detail': 'Cannot delete subcategory with associated products.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)

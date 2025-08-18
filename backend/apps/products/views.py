from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from .filters import ProductFilter
from .models import Product, ProductImage, ProductTag, Tag
from .serializers import (
    ProductCreateUpdateSerializer,
    ProductDetailSerializer,
    ProductImageSerializer,
    ProductImageUploadSerializer,
    ProductInventoryUpdateSerializer,
    ProductListSerializer,
    ProductTagSerializer,
    TagSerializer,
)


class ProductListCreateView(generics.ListCreateAPIView):
    """List all products or create a new one."""

    filterset_class = ProductFilter
    search_fields = ['name', 'description', 'sku']
    ordering_fields = ['price', 'created_at', 'name']

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ProductCreateUpdateSerializer
        return ProductListSerializer

    def get_queryset(self):
        queryset = Product.objects.select_related(
            'category', 'sub_category'
        ).prefetch_related(
            'tags',
            Prefetch('images', queryset=ProductImage.objects.filter(is_primary=True))
        )

        # Non-admin users only see active products that aren't referral-only
        if not self.request.user.is_authenticated or self.request.user.role != 'admin':
            queryset = queryset.filter(
                status='active',
                category__status='active',
                sub_category__status='active'
            ).exclude(tags__name=Tag.TagName.REFERRAL_ONLY)

        return queryset


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a product."""

    lookup_field = 'pk'

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.request.method in ['PATCH', 'PUT']:
            return ProductCreateUpdateSerializer
        return ProductDetailSerializer

    def get_queryset(self):
        queryset = Product.objects.select_related(
            'category', 'sub_category'
        ).prefetch_related('tags', 'images')

        if not self.request.user.is_authenticated or self.request.user.role != 'admin':
            queryset = queryset.filter(
                status='active',
                category__status='active',
                sub_category__status='active'
            )

        return queryset


class ProductImageUploadView(APIView):
    """Upload images for a product."""

    permission_classes = [IsAdmin]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response(
                {'detail': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProductImageUploadSerializer(
            data=request.data,
            context={'product': product, 'request': request}
        )
        serializer.is_valid(raise_exception=True)

        image = ProductImage.objects.create(
            product=product,
            **serializer.validated_data
        )

        return Response(
            ProductImageSerializer(image, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )


class ProductImageDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a product image."""

    permission_classes = [IsAdmin]
    serializer_class = ProductImageSerializer

    def get_queryset(self):
        return ProductImage.objects.filter(product_id=self.kwargs['product_pk'])

    def get_object(self):
        return self.get_queryset().get(pk=self.kwargs['pk'])


class ProductInventoryView(APIView):
    """Update product inventory."""

    permission_classes = [IsAdmin]

    def patch(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response(
                {'detail': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProductInventoryUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        quantity = serializer.validated_data['quantity']
        operation = serializer.validated_data['operation']

        if operation == 'set':
            product.quantity = quantity
        elif operation == 'add':
            product.quantity += quantity
        elif operation == 'subtract':
            product.quantity = max(0, product.quantity - quantity)

        product.save()

        return Response({
            'detail': 'Inventory updated.',
            'quantity': product.quantity
        })


class ProductTagView(APIView):
    """Add or remove tags from a product."""

    permission_classes = [IsAdmin]

    def post(self, request, pk):
        """Add a tag to a product."""
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response(
                {'detail': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProductTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        tag = Tag.objects.get(id=serializer.validated_data['tag_id'])

        ProductTag.objects.get_or_create(product=product, tag=tag)

        return Response({'detail': f'Tag "{tag.get_name_display()}" added to product.'})

    def delete(self, request, pk, tag_pk):
        """Remove a tag from a product."""
        try:
            product = Product.objects.get(pk=pk)
            tag = Tag.objects.get(pk=tag_pk)
        except (Product.DoesNotExist, Tag.DoesNotExist):
            return Response(
                {'detail': 'Product or tag not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if tag.is_system:
            return Response(
                {'detail': 'System tags cannot be manually removed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        ProductTag.objects.filter(product=product, tag=tag).delete()

        return Response({'detail': f'Tag "{tag.get_name_display()}" removed from product.'})


class PremiumProductsView(generics.ListAPIView):
    """List premium products."""

    serializer_class = ProductListSerializer
    permission_classes = [AllowAny]
    filterset_class = ProductFilter

    def get_queryset(self):
        return Product.objects.filter(
            status='active',
            category__status='active',
            sub_category__status='active',
            tags__name=Tag.TagName.PREMIUM
        ).select_related('category', 'sub_category').prefetch_related(
            'tags',
            Prefetch('images', queryset=ProductImage.objects.filter(is_primary=True))
        ).distinct()


class BiddingProductsView(generics.ListAPIView):
    """List bidding-enabled products."""

    serializer_class = ProductListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Product.objects.filter(
            status='active',
            category__status='active',
            sub_category__status='active',
            tags__name=Tag.TagName.BIDDING_ENABLED
        ).select_related('category', 'sub_category').prefetch_related(
            'tags',
            Prefetch('images', queryset=ProductImage.objects.filter(is_primary=True))
        ).distinct()


# Tag Views
class TagListView(generics.ListAPIView):
    """List all available tags."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [AllowAny]

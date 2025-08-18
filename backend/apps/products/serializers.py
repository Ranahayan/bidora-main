from django.conf import settings
from rest_framework import serializers

from apps.categories.serializers import CategoryMinimalSerializer, SubCategoryMinimalSerializer
from .models import Product, ProductImage, ProductTag, Tag


class TagSerializer(serializers.ModelSerializer):
    """Serializer for tags."""

    display_name = serializers.CharField(source='get_name_display', read_only=True)

    class Meta:
        model = Tag
        fields = ['id', 'name', 'display_name', 'is_system']


class ProductImageSerializer(serializers.ModelSerializer):
    """Serializer for product images."""

    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'image_url', 'is_primary', 'sort_order', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None


class ProductListSerializer(serializers.ModelSerializer):
    """Serializer for product listing."""

    category = CategoryMinimalSerializer(read_only=True)
    sub_category = SubCategoryMinimalSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    primary_image = ProductImageSerializer(read_only=True)
    is_sold_out = serializers.ReadOnlyField()
    is_bidding_enabled = serializers.ReadOnlyField()
    is_premium = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'name', 'slug', 'price', 'quantity',
            'gender', 'size', 'category', 'sub_category', 'tags', 'primary_image',
            'status', 'is_sold_out', 'is_bidding_enabled', 'is_premium',
            'created_at', 'updated_at'
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    """Serializer for product detail."""

    category = CategoryMinimalSerializer(read_only=True)
    sub_category = SubCategoryMinimalSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    primary_image = ProductImageSerializer(read_only=True)
    is_sold_out = serializers.ReadOnlyField()
    is_bidding_enabled = serializers.ReadOnlyField()
    is_premium = serializers.ReadOnlyField()
    is_referral_only = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'name', 'slug', 'description', 'price', 'quantity',
            'gender', 'size', 'category', 'sub_category', 'tags', 'images',
            'primary_image', 'status', 'is_sold_out', 'is_bidding_enabled', 'is_premium',
            'is_referral_only', 'created_at', 'updated_at'
        ]


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating products."""

    class Meta:
        model = Product
        fields = [
            'name', 'description', 'category', 'sub_category',
            'price', 'quantity', 'status'
        ]

    def validate(self, attrs):
        category = attrs.get('category')
        sub_category = attrs.get('sub_category')

        if sub_category and category:
            if sub_category.category != category:
                raise serializers.ValidationError({
                    'sub_category': 'Sub-category must belong to the selected category.'
                })

        return attrs


class ProductInventoryUpdateSerializer(serializers.Serializer):
    """Serializer for updating product inventory."""

    quantity = serializers.IntegerField(min_value=0)
    operation = serializers.ChoiceField(
        choices=['set', 'add', 'subtract'],
        default='set'
    )


class ProductImageUploadSerializer(serializers.ModelSerializer):
    """Serializer for uploading product images."""

    class Meta:
        model = ProductImage
        fields = ['image', 'is_primary', 'sort_order']

    def validate_image(self, value):
        # Check file size
        max_size = settings.MAX_IMAGE_SIZE_MB * 1024 * 1024
        if value.size > max_size:
            raise serializers.ValidationError(
                f'Image size must be less than {settings.MAX_IMAGE_SIZE_MB}MB.'
            )

        # Check content type
        if value.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise serializers.ValidationError(
                'Invalid image type. Allowed types: JPEG, PNG, WEBP.'
            )

        return value

    def validate(self, attrs):
        product = self.context.get('product')
        if product and product.images.count() >= settings.MAX_IMAGES_PER_PRODUCT:
            raise serializers.ValidationError(
                f'Maximum {settings.MAX_IMAGES_PER_PRODUCT} images allowed per product.'
            )
        return attrs


class ProductTagSerializer(serializers.Serializer):
    """Serializer for adding tags to products."""

    tag_id = serializers.UUIDField()

    def validate_tag_id(self, value):
        try:
            tag = Tag.objects.get(id=value)
            if tag.is_system:
                raise serializers.ValidationError('System tags cannot be manually assigned.')
            return value
        except Tag.DoesNotExist:
            raise serializers.ValidationError('Tag not found.')

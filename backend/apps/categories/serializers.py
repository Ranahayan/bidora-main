from rest_framework import serializers

from .models import Category, SubCategory


class SubCategorySerializer(serializers.ModelSerializer):
    """Serializer for sub-categories."""

    category_name = serializers.CharField(source='category.name', read_only=True)
    is_active = serializers.ReadOnlyField()

    class Meta:
        model = SubCategory
        fields = [
            'id', 'category', 'category_name', 'name', 'slug',
            'status', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']


class SubCategoryMinimalSerializer(serializers.ModelSerializer):
    """Minimal serializer for sub-categories (nested use)."""

    class Meta:
        model = SubCategory
        fields = ['id', 'name', 'slug', 'status']


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for categories."""

    subcategories = SubCategoryMinimalSerializer(many=True, read_only=True)
    subcategory_count = serializers.SerializerMethodField()
    is_active = serializers.ReadOnlyField()

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'status', 'is_active',
            'subcategories', 'subcategory_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']

    def get_subcategory_count(self, obj):
        return obj.subcategories.count()


class CategoryMinimalSerializer(serializers.ModelSerializer):
    """Minimal serializer for categories (dropdown/list use)."""

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'status']


class CategoryCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating categories."""

    class Meta:
        model = Category
        fields = ['name', 'status']


class SubCategoryCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating sub-categories."""

    class Meta:
        model = SubCategory
        fields = ['category', 'name', 'status']

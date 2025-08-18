from django.contrib import admin

from .models import Product, ProductImage, ProductTag, Tag


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    max_num = 4


class ProductTagInline(admin.TabularInline):
    model = ProductTag
    extra = 1


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_system', 'created_at']
    list_filter = ['is_system']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['sku', 'name', 'category', 'sub_category', 'price', 'quantity', 'status', 'created_at']
    list_filter = ['status', 'category', 'sub_category', 'tags']
    search_fields = ['name', 'sku', 'description']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline, ProductTagInline]
    readonly_fields = ['sku']


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'is_primary', 'sort_order', 'created_at']
    list_filter = ['is_primary']

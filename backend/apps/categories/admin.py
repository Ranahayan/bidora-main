from django.contrib import admin

from .models import Category, SubCategory


class SubCategoryInline(admin.TabularInline):
    model = SubCategory
    extra = 1
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'status', 'subcategory_count', 'created_at']
    list_filter = ['status']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [SubCategoryInline]

    def subcategory_count(self, obj):
        return obj.subcategories.count()
    subcategory_count.short_description = 'Subcategories'


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'slug', 'status', 'created_at']
    list_filter = ['status', 'category']
    search_fields = ['name', 'category__name']
    prepopulated_fields = {'slug': ('name',)}

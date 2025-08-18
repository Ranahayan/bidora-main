import django_filters

from .models import Product, Tag


class ProductFilter(django_filters.FilterSet):
    """Filter for products."""

    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    category = django_filters.UUIDFilter(field_name='category__id')
    sub_category = django_filters.UUIDFilter(field_name='sub_category__id')
    gender = django_filters.CharFilter(field_name='gender')
    size = django_filters.CharFilter(field_name='size')
    tag = django_filters.CharFilter(method='filter_by_tag')
    is_bidding = django_filters.BooleanFilter(method='filter_bidding')
    is_premium = django_filters.BooleanFilter(method='filter_premium')
    in_stock = django_filters.BooleanFilter(method='filter_in_stock')

    class Meta:
        model = Product
        fields = ['status', 'category', 'sub_category', 'gender', 'size']

    def filter_by_tag(self, queryset, name, value):
        return queryset.filter(tags__name=value)

    def filter_bidding(self, queryset, name, value):
        if value:
            return queryset.filter(tags__name=Tag.TagName.BIDDING_ENABLED)
        return queryset.exclude(tags__name=Tag.TagName.BIDDING_ENABLED)

    def filter_premium(self, queryset, name, value):
        if value:
            return queryset.filter(tags__name=Tag.TagName.PREMIUM)
        return queryset.exclude(tags__name=Tag.TagName.PREMIUM)

    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(quantity__gt=0)
        return queryset.filter(quantity=0)

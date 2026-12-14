import django_filters
from .models import Product


class ProductFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name='default_price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='default_price', lookup_expr='lte')
    category_slug = django_filters.CharFilter(field_name='category__slug', lookup_expr='exact')
    store_slug = django_filters.CharFilter(field_name='stores__slug', lookup_expr='exact')
    is_free = django_filters.BooleanFilter(method='filter_is_free')

    class Meta:
        model = Product
        fields = ['category']

    def filter_is_free(self, queryset, name, value):
        if value is True:
            return queryset.filter(default_price=0)
        elif value is False:
            return queryset.filter(default_price__gt=0)
        return queryset
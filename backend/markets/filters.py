import django_filters
from django.db.models import Q
from .models import Market


class MarketFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=Market.STATUS_CHOICES)
    category = django_filters.CharFilter(field_name='category', lookup_expr='icontains')
    creator = django_filters.CharFilter(field_name='creator__username', lookup_expr='icontains')
    min_liquidity = django_filters.NumberFilter(field_name='total_liquidity', lookup_expr='gte')
    max_liquidity = django_filters.NumberFilter(field_name='total_liquidity', lookup_expr='lte')
    min_fee = django_filters.NumberFilter(field_name='fee', lookup_expr='gte')
    max_fee = django_filters.NumberFilter(field_name='fee', lookup_expr='lte')
    end_time_after = django_filters.DateTimeFilter(field_name='end_time', lookup_expr='gte')
    end_time_before = django_filters.DateTimeFilter(field_name='end_time', lookup_expr='lte')
    is_active = django_filters.BooleanFilter(method='filter_is_active')
    
    class Meta:
        model = Market
        fields = ['status', 'category', 'creator', 'min_liquidity', 'max_liquidity', 
                 'min_fee', 'max_fee', 'end_time_after', 'end_time_before', 'is_active']
    
    def filter_is_active(self, queryset, name, value):
        from django.utils import timezone
        if value:
            return queryset.filter(
                status='active',
                end_time__gt=timezone.now()
            )
        else:
            return queryset.filter(
                Q(status__in=['ended', 'resolved', 'cancelled']) |
                Q(end_time__lte=timezone.now())
            )

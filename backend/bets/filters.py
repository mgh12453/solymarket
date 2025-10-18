import django_filters
from .models import Bet


class BetFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=Bet.STATUS_CHOICES)
    outcome = django_filters.NumberFilter()
    market = django_filters.NumberFilter(field_name='market__id')
    min_amount = django_filters.NumberFilter(field_name='amount', lookup_expr='gte')
    max_amount = django_filters.NumberFilter(field_name='amount', lookup_expr='lte')
    min_odds = django_filters.NumberFilter(field_name='odds', lookup_expr='gte')
    max_odds = django_filters.NumberFilter(field_name='odds', lookup_expr='lte')
    matched = django_filters.BooleanFilter()
    claimed = django_filters.BooleanFilter()
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    
    class Meta:
        model = Bet
        fields = ['status', 'outcome', 'market', 'min_amount', 'max_amount',
                 'min_odds', 'max_odds', 'matched', 'claimed', 'created_after', 'created_before']

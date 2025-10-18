from django.urls import path
from . import views

urlpatterns = [
    path('', views.MarketListCreateView.as_view(), name='market-list-create'),
    path('<int:pk>/', views.MarketDetailView.as_view(), name='market-detail'),
    path('<int:market_id>/resolve/', views.resolve_market, name='market-resolve'),
    path('<int:market_id>/add-liquidity/', views.add_liquidity, name='market-add-liquidity'),
    path('<int:market_id>/comments/', views.MarketCommentListCreateView.as_view(), name='market-comments'),
    path('templates/', views.MarketTemplateListView.as_view(), name='market-templates'),
    path('stats/', views.market_stats, name='market-stats'),
]

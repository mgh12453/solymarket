from django.urls import path
from . import views

urlpatterns = [
    path('sync/market/<int:market_id>/', views.sync_market, name='sync-market'),
    path('sync/bet/<int:bet_id>/', views.sync_bet, name='sync-bet'),
    path('status/', views.blockchain_status, name='blockchain-status'),
]

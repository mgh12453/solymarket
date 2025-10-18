from django.urls import path
from . import views

urlpatterns = [
    path('', views.BetListCreateView.as_view(), name='bet-list-create'),
    path('<int:pk>/', views.BetDetailView.as_view(), name='bet-detail'),
    path('<int:bet_id>/claim/', views.claim_winnings, name='bet-claim'),
    path('<int:bet_id>/cancel/', views.cancel_bet, name='bet-cancel'),
    path('matches/', views.BetMatchListView.as_view(), name='bet-matches'),
    path('stats/', views.bet_stats, name='bet-stats'),
    path('market/<int:market_id>/', views.public_bets, name='market-bets'),
]

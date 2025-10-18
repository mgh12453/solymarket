from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/<int:user_id>/', views.UserProfileDetailView.as_view(), name='user-profile-detail'),
    path('stats/', views.user_stats, name='user-stats'),
    path('wallet/', views.update_wallet_address, name='update-wallet'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
]

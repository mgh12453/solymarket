from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

from .models import UserProfile
from .serializers import UserSerializer, UserRegistrationSerializer, UserProfileSerializer


class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class UserProfileDetailView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return get_object_or_404(User, id=self.kwargs['user_id'])


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_stats(request):
    """Get user statistics"""
    user = request.user
    profile = user.profile
    
    # Calculate additional stats
    from bets.models import Bet
    from markets.models import Market
    
    user_bets = Bet.objects.filter(user=user)
    user_markets = Market.objects.filter(creator=user)
    
    stats = {
        'total_bets': user_bets.count(),
        'total_markets_created': user_markets.count(),
        'total_volume': float(profile.total_volume),
        'total_winnings': float(profile.total_winnings),
        'win_rate': float(profile.win_rate),
        'active_bets': user_bets.filter(status='pending').count(),
        'matched_bets': user_bets.filter(matched=True).count(),
        'resolved_markets': user_markets.filter(status='resolved').count(),
    }
    
    return Response(stats)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_wallet_address(request):
    """Update user's wallet address"""
    wallet_address = request.data.get('wallet_address', '').strip()
    
    if not wallet_address:
        return Response(
            {'error': 'Wallet address is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Basic validation for Ethereum address format
    if not wallet_address.startswith('0x') or len(wallet_address) != 42:
        return Response(
            {'error': 'Invalid wallet address format'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    request.user.profile.wallet_address = wallet_address
    request.user.profile.save()
    
    return Response({'success': True, 'wallet_address': wallet_address})


@api_view(['GET'])
def leaderboard(request):
    """Get user leaderboard"""
    from django.db.models import Sum, Count
    
    # Top users by total volume
    top_volume = User.objects.annotate(
        total_volume=Sum('bets__amount')
    ).filter(total_volume__gt=0).order_by('-total_volume')[:10]
    
    # Top users by win rate
    from bets.models import Bet
    from django.db.models import Case, When, F, DecimalField
    
    top_winners = User.objects.annotate(
        total_bets=Count('bets'),
        winning_bets=Count(
            Case(
                When(bets__outcome=F('bets__market__winning_outcome'), then=1),
                output_field=models.IntegerField()
            )
        )
    ).filter(total_bets__gt=0).annotate(
        win_rate=Case(
            When(total_bets__gt=0, then=F('winning_bets') * 100.0 / F('total_bets')),
            default=0,
            output_field=DecimalField(max_digits=5, decimal_places=2)
        )
    ).order_by('-win_rate')[:10]
    
    # Top market creators
    top_creators = User.objects.annotate(
        markets_created=Count('created_markets')
    ).filter(markets_created__gt=0).order_by('-markets_created')[:10]
    
    return Response({
        'top_volume': UserSerializer(top_volume, many=True).data,
        'top_winners': UserSerializer(top_winners, many=True).data,
        'top_creators': UserSerializer(top_creators, many=True).data,
    })
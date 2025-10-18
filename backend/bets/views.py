from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Sum, Count, Avg
from django.shortcuts import get_object_or_404

from .models import Bet, BetMatch, BetHistory
from .serializers import (
    BetSerializer, BetCreateSerializer, BetMatchSerializer, BetStatsSerializer
)
from .filters import BetFilter
from blockchain.services import BlockchainService


class BetListCreateView(generics.ListCreateAPIView):
    serializer_class = BetSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = BetFilter
    ordering_fields = ['created_at', 'amount', 'odds', 'potential_payout']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BetCreateSerializer
        return BetSerializer
    
    def get_queryset(self):
        return Bet.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        # Create bet on blockchain first
        blockchain_service = BlockchainService()
        blockchain_id = blockchain_service.place_bet(
            market_id=serializer.validated_data['market'].blockchain_id,
            outcome=serializer.validated_data['outcome'],
            amount=float(serializer.validated_data['amount']),
            min_odds=serializer.validated_data.get('min_odds', 0)
        )
        
        # Save with blockchain ID
        bet = serializer.save(blockchain_id=blockchain_id)
        
        # Create history entry
        BetHistory.objects.create(
            bet=bet,
            action='created',
            amount=bet.amount
        )


class BetDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BetSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Bet.objects.filter(user=self.request.user)


class BetMatchListView(generics.ListAPIView):
    serializer_class = BetMatchSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return BetMatch.objects.filter(
            Q(bet1__user=self.request.user) | Q(bet2__user=self.request.user)
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def claim_winnings(request, bet_id):
    bet = get_object_or_404(Bet, id=bet_id, user=request.user)
    
    if not bet.can_claim:
        return Response(
            {'error': 'Cannot claim winnings at this time'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Claim on blockchain
    blockchain_service = BlockchainService()
    success = blockchain_service.claim_winnings(bet_id=bet.blockchain_id)
    
    if success:
        # Update local bet
        bet.claimed = True
        bet.claimed_at = timezone.now()
        bet.save()
        
        # Create history entry
        BetHistory.objects.create(
            bet=bet,
            action='claimed',
            amount=bet.actual_payout
        )
        
        return Response({'success': True})
    
    return Response(
        {'error': 'Failed to claim winnings'},
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_bet(request, bet_id):
    bet = get_object_or_404(Bet, id=bet_id, user=request.user)
    
    if bet.status != 'pending':
        return Response(
            {'error': 'Cannot cancel bet'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Cancel on blockchain
    blockchain_service = BlockchainService()
    success = blockchain_service.cancel_bet(bet_id=bet.blockchain_id)
    
    if success:
        # Update local bet
        bet.status = 'cancelled'
        bet.save()
        
        # Create history entry
        BetHistory.objects.create(
            bet=bet,
            action='cancelled',
            amount=bet.amount
        )
        
        return Response({'success': True})
    
    return Response(
        {'error': 'Failed to cancel bet'},
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def bet_stats(request):
    user_bets = Bet.objects.filter(user=request.user)
    
    stats = {
        'total_bets': user_bets.count(),
        'total_volume': user_bets.aggregate(total=Sum('amount'))['total'] or 0,
        'total_payout': user_bets.aggregate(total=Sum('actual_payout'))['total'] or 0,
        'win_rate': 0,  # Calculate based on resolved bets
        'avg_bet_size': user_bets.aggregate(avg=Avg('amount'))['avg'] or 0,
        'pending_bets': user_bets.filter(status='pending').count(),
        'matched_bets': user_bets.filter(matched=True).count(),
    }
    
    # Calculate win rate
    resolved_bets = user_bets.filter(market__status='resolved')
    if resolved_bets.exists():
        winning_bets = resolved_bets.filter(
            outcome=models.F('market__winning_outcome')
        ).count()
        stats['win_rate'] = (winning_bets / resolved_bets.count()) * 100
    
    serializer = BetStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
def public_bets(request, market_id):
    """Get all bets for a specific market (public view)"""
    bets = Bet.objects.filter(market_id=market_id).select_related('user', 'market')
    
    # Apply filters
    status_filter = request.GET.get('status')
    if status_filter:
        bets = bets.filter(status=status_filter)
    
    outcome_filter = request.GET.get('outcome')
    if outcome_filter:
        bets = bets.filter(outcome=outcome_filter)
    
    serializer = BetSerializer(bets, many=True)
    return Response(serializer.data)

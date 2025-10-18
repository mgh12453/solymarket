from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Sum, Count, Avg
from django.utils import timezone
from django.shortcuts import get_object_or_404

from .models import Market, MarketTemplate, MarketResolution, MarketComment
from .serializers import (
    MarketSerializer, MarketCreateSerializer, MarketTemplateSerializer,
    MarketResolutionSerializer, MarketCommentSerializer, MarketStatsSerializer
)
from .filters import MarketFilter
from blockchain.services import BlockchainService


class MarketListCreateView(generics.ListCreateAPIView):
    queryset = Market.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = MarketFilter
    search_fields = ['question', 'description', 'category']
    ordering_fields = ['created_at', 'end_time', 'total_liquidity', 'total_volume']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return MarketCreateSerializer
        return MarketSerializer
    
    def perform_create(self, serializer):
        # Create market on blockchain first
        blockchain_service = BlockchainService()
        blockchain_id = blockchain_service.create_market(
            question=serializer.validated_data['question'],
            end_time=int(serializer.validated_data['end_time'].timestamp()),
            resolution_time=int(serializer.validated_data['resolution_time'].timestamp()),
            fee=serializer.validated_data['fee']
        )
        
        # Save with blockchain ID
        serializer.save(blockchain_id=blockchain_id)


class MarketDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Market.objects.all()
    serializer_class = MarketSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return MarketCreateSerializer
        return MarketSerializer


class MarketTemplateListView(generics.ListAPIView):
    queryset = MarketTemplate.objects.filter(active=True)
    serializer_class = MarketTemplateSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class MarketCommentListCreateView(generics.ListCreateAPIView):
    serializer_class = MarketCommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        market_id = self.kwargs['market_id']
        return MarketComment.objects.filter(market_id=market_id)
    
    def perform_create(self, serializer):
        market = get_object_or_404(Market, id=self.kwargs['market_id'])
        serializer.save(user=self.request.user, market=market)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resolve_market(request, market_id):
    market = get_object_or_404(Market, id=market_id)
    
    if not market.can_resolve:
        return Response(
            {'error': 'Market cannot be resolved at this time'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    serializer = MarketResolutionSerializer(data=request.data)
    if serializer.is_valid():
        # Resolve on blockchain
        blockchain_service = BlockchainService()
        blockchain_service.resolve_market(
            market_id=market.blockchain_id,
            winning_outcome=serializer.validated_data['winning_outcome']
        )
        
        # Update market status
        market.status = 'resolved'
        market.winning_outcome = serializer.validated_data['winning_outcome']
        market.resolved_at = timezone.now()
        market.save()
        
        # Create resolution record
        resolution = serializer.save(
            market=market,
            resolved_by=request.user
        )
        
        return Response(MarketResolutionSerializer(resolution).data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def market_stats(request):
    stats = {
        'total_markets': Market.objects.count(),
        'active_markets': Market.objects.filter(status='active').count(),
        'total_volume': Market.objects.aggregate(
            total=Sum('total_volume')
        )['total'] or 0,
        'total_liquidity': Market.objects.aggregate(
            total=Sum('total_liquidity')
        )['total'] or 0,
        'avg_fee': Market.objects.aggregate(
            avg=Avg('fee')
        )['avg'] or 0,
    }
    
    serializer = MarketStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_liquidity(request, market_id):
    market = get_object_or_404(Market, id=market_id)
    amount = request.data.get('amount')
    
    if not amount or amount <= 0:
        return Response(
            {'error': 'Invalid amount'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Add liquidity on blockchain
    blockchain_service = BlockchainService()
    success = blockchain_service.add_liquidity(
        market_id=market.blockchain_id,
        amount=amount
    )
    
    if success:
        # Update local market data
        market.total_liquidity += amount
        market.outcome_0_liquidity += amount / 2
        market.outcome_1_liquidity += amount / 2
        market.save()
        
        return Response({'success': True})
    
    return Response(
        {'error': 'Failed to add liquidity'},
        status=status.HTTP_400_BAD_REQUEST
    )

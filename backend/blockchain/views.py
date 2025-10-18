from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .services import BlockchainService


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sync_market(request, market_id):
    """Sync market data from blockchain"""
    from markets.models import Market
    
    market = get_object_or_404(Market, id=market_id)
    blockchain_service = BlockchainService()
    
    success = blockchain_service.sync_market_data(market.blockchain_id)
    
    if success:
        return Response({'success': True, 'message': 'Market synced successfully'})
    else:
        return Response(
            {'success': False, 'message': 'Failed to sync market'},
            status=400
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sync_bet(request, bet_id):
    """Sync bet data from blockchain"""
    from bets.models import Bet
    
    bet = get_object_or_404(Bet, id=bet_id, user=request.user)
    blockchain_service = BlockchainService()
    
    blockchain_data = blockchain_service.get_bet_data(bet.blockchain_id)
    
    if blockchain_data:
        # Update bet data
        bet.matched = blockchain_data['matched']
        bet.matched_amount = blockchain_data['matched_amount']
        bet.odds = blockchain_data['odds']
        
        if blockchain_data['matched']:
            bet.status = 'matched'
        
        bet.save()
        
        return Response({'success': True, 'message': 'Bet synced successfully'})
    else:
        return Response(
            {'success': False, 'message': 'Failed to sync bet'},
            status=400
        )


@api_view(['GET'])
def blockchain_status(request):
    """Get blockchain connection status"""
    blockchain_service = BlockchainService()
    
    try:
        # Test connection
        latest_block = blockchain_service.w3.eth.block_number
        is_connected = True
    except Exception as e:
        latest_block = None
        is_connected = False
    
    return Response({
        'connected': is_connected,
        'latest_block': latest_block,
        'network': f'sonic-{blockchain_service.network}',
        'rpc_url': blockchain_service.w3.provider.endpoint_uri,
        'chain_id': 64165 if blockchain_service.network == 'testnet' else 146
    })

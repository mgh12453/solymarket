from rest_framework import serializers
from .models import Bet, BetMatch, BetHistory
from markets.serializers import MarketSerializer


class BetHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BetHistory
        fields = ['action', 'amount', 'details', 'created_at']


class BetSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    market = MarketSerializer(read_only=True)
    is_winning = serializers.ReadOnlyField()
    can_claim = serializers.ReadOnlyField()
    history = BetHistorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Bet
        fields = [
            'id', 'blockchain_id', 'user', 'market', 'outcome', 'amount',
            'odds', 'min_odds', 'status', 'matched', 'matched_amount',
            'matched_with', 'created_at', 'matched_at', 'potential_payout',
            'actual_payout', 'claimed', 'claimed_at', 'is_winning',
            'can_claim', 'history'
        ]
        read_only_fields = ['user', 'created_at', 'matched_at', 'potential_payout']


class BetCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bet
        fields = ['market', 'outcome', 'amount', 'min_odds']
    
    def validate_amount(self, value):
        if value < 0.01:
            raise serializers.ValidationError("Minimum bet amount is 0.01 USDC")
        return value
    
    def validate_outcome(self, value):
        if value not in [0, 1]:
            raise serializers.ValidationError("Outcome must be 0 or 1")
        return value
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class BetMatchSerializer(serializers.ModelSerializer):
    bet1 = BetSerializer(read_only=True)
    bet2 = BetSerializer(read_only=True)
    
    class Meta:
        model = BetMatch
        fields = ['bet1', 'bet2', 'amount', 'created_at']


class BetStatsSerializer(serializers.Serializer):
    total_bets = serializers.IntegerField()
    total_volume = serializers.DecimalField(max_digits=20, decimal_places=6)
    total_payout = serializers.DecimalField(max_digits=20, decimal_places=6)
    win_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    avg_bet_size = serializers.DecimalField(max_digits=20, decimal_places=6)
    pending_bets = serializers.IntegerField()
    matched_bets = serializers.IntegerField()

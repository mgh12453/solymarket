from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Market, MarketTemplate, MarketResolution, MarketComment


class MarketTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketTemplate
        fields = '__all__'


class MarketCommentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = MarketComment
        fields = ['id', 'user', 'content', 'created_at', 'updated_at']
        read_only_fields = ['user', 'created_at', 'updated_at']


class MarketSerializer(serializers.ModelSerializer):
    creator = serializers.StringRelatedField(read_only=True)
    comments = MarketCommentSerializer(many=True, read_only=True)
    is_active = serializers.ReadOnlyField()
    can_resolve = serializers.ReadOnlyField()
    total_volume = serializers.ReadOnlyField()
    
    class Meta:
        model = Market
        fields = [
            'id', 'blockchain_id', 'creator', 'question', 'description',
            'created_at', 'end_time', 'resolution_time', 'resolved_at',
            'fee', 'status', 'winning_outcome', 'total_liquidity',
            'outcome_0_liquidity', 'outcome_1_liquidity',
            'outcome_0_odds', 'outcome_1_odds', 'category', 'tags',
            'image_url', 'is_active', 'can_resolve', 'total_volume',
            'comments'
        ]
        read_only_fields = ['creator', 'created_at', 'resolved_at', 'status']
    
    def validate_end_time(self, value):
        from django.utils import timezone
        if value <= timezone.now():
            raise serializers.ValidationError("End time must be in the future")
        return value
    
    def validate_resolution_time(self, value):
        end_time = self.initial_data.get('end_time')
        if end_time and value <= end_time:
            raise serializers.ValidationError("Resolution time must be after end time")
        return value


class MarketCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Market
        fields = [
            'question', 'description', 'end_time', 'resolution_time',
            'fee', 'category', 'tags', 'image_url'
        ]
    
    def create(self, validated_data):
        validated_data['creator'] = self.context['request'].user
        return super().create(validated_data)


class MarketResolutionSerializer(serializers.ModelSerializer):
    resolved_by = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = MarketResolution
        fields = [
            'winning_outcome', 'resolution_reason', 'resolved_by',
            'resolved_at', 'total_payout'
        ]
        read_only_fields = ['resolved_by', 'resolved_at', 'total_payout']


class MarketStatsSerializer(serializers.Serializer):
    total_markets = serializers.IntegerField()
    active_markets = serializers.IntegerField()
    total_volume = serializers.DecimalField(max_digits=20, decimal_places=6)
    total_liquidity = serializers.DecimalField(max_digits=20, decimal_places=6)
    avg_fee = serializers.DecimalField(max_digits=5, decimal_places=2)

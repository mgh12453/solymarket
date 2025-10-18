from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class MarketTemplate(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    default_fee = models.PositiveIntegerField(validators=[MinValueValidator(0), MaxValueValidator(1000)])
    min_duration_hours = models.PositiveIntegerField()
    max_duration_days = models.PositiveIntegerField()
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class Market(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('ended', 'Ended'),
        ('resolved', 'Resolved'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Basic info
    id = models.AutoField(primary_key=True)
    blockchain_id = models.PositiveIntegerField(unique=True, null=True, blank=True)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_markets')
    question = models.TextField()
    description = models.TextField(blank=True)
    
    # Timing
    created_at = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField()
    resolution_time = models.DateTimeField()
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    # Market parameters
    fee = models.PositiveIntegerField(validators=[MinValueValidator(0), MaxValueValidator(1000)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    winning_outcome = models.PositiveIntegerField(null=True, blank=True)
    
    # Liquidity and odds
    total_liquidity = models.DecimalField(max_digits=20, decimal_places=6, default=0)
    outcome_0_liquidity = models.DecimalField(max_digits=20, decimal_places=6, default=0)
    outcome_1_liquidity = models.DecimalField(max_digits=20, decimal_places=6, default=0)
    outcome_0_odds = models.PositiveIntegerField(default=10000)  # In basis points
    outcome_1_odds = models.PositiveIntegerField(default=10000)
    
    # Metadata
    category = models.CharField(max_length=50, blank=True)
    tags = models.JSONField(default=list, blank=True)
    image_url = models.URLField(blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Market {self.id}: {self.question[:50]}..."
    
    @property
    def is_active(self):
        return self.status == 'active' and self.end_time > timezone.now()
    
    @property
    def can_resolve(self):
        return (self.status == 'ended' and 
                self.resolution_time <= timezone.now() and 
                not self.resolved_at)
    
    @property
    def total_volume(self):
        return self.bets.aggregate(total=models.Sum('amount'))['total'] or 0


class MarketResolution(models.Model):
    market = models.OneToOneField(Market, on_delete=models.CASCADE, related_name='resolution')
    winning_outcome = models.PositiveIntegerField()
    resolution_reason = models.TextField()
    resolved_by = models.ForeignKey(User, on_delete=models.CASCADE)
    resolved_at = models.DateTimeField(auto_now_add=True)
    total_payout = models.DecimalField(max_digits=20, decimal_places=6, default=0)
    
    def __str__(self):
        return f"Resolution for Market {self.market.id}: Outcome {self.winning_outcome}"


class MarketComment(models.Model):
    market = models.ForeignKey(Market, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Comment by {self.user.username} on Market {self.market.id}"

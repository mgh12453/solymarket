from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Bet(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('matched', 'Matched'),
        ('won', 'Won'),
        ('lost', 'Lost'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Basic info
    id = models.AutoField(primary_key=True)
    blockchain_id = models.PositiveIntegerField(unique=True, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bets')
    market = models.ForeignKey('markets.Market', on_delete=models.CASCADE, related_name='bets')
    
    # Bet details
    outcome = models.PositiveIntegerField(validators=[MinValueValidator(0)])
    amount = models.DecimalField(max_digits=20, decimal_places=6, validators=[MinValueValidator(Decimal('0.01'))])
    odds = models.PositiveIntegerField()  # In basis points
    min_odds = models.PositiveIntegerField(null=True, blank=True)
    
    # Status and matching
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    matched = models.BooleanField(default=False)
    matched_amount = models.DecimalField(max_digits=20, decimal_places=6, default=0)
    matched_with = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='matched_bets'
    )
    
    # Timing
    created_at = models.DateTimeField(auto_now_add=True)
    matched_at = models.DateTimeField(null=True, blank=True)
    
    # Payout
    potential_payout = models.DecimalField(max_digits=20, decimal_places=6, default=0)
    actual_payout = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True)
    claimed = models.BooleanField(default=False)
    claimed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Bet {self.id}: {self.user.username} on Market {self.market.id}"
    
    def save(self, *args, **kwargs):
        # Calculate potential payout
        self.potential_payout = (self.amount * self.odds) / 10000
        super().save(*args, **kwargs)
    
    @property
    def is_winning(self):
        if not self.market.resolved_at:
            return None
        return self.outcome == self.market.winning_outcome
    
    @property
    def can_claim(self):
        return (self.market.status == 'resolved' and 
                not self.claimed and 
                self.actual_payout is not None)


class BetMatch(models.Model):
    bet1 = models.ForeignKey(Bet, on_delete=models.CASCADE, related_name='matches_as_bet1')
    bet2 = models.ForeignKey(Bet, on_delete=models.CASCADE, related_name='matches_as_bet2')
    amount = models.DecimalField(max_digits=20, decimal_places=6)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['bet1', 'bet2']
    
    def __str__(self):
        return f"Match: Bet {self.bet1.id} <-> Bet {self.bet2.id}"


class BetHistory(models.Model):
    ACTION_CHOICES = [
        ('created', 'Created'),
        ('matched', 'Matched'),
        ('won', 'Won'),
        ('lost', 'Lost'),
        ('claimed', 'Claimed'),
        ('cancelled', 'Cancelled'),
    ]
    
    bet = models.ForeignKey(Bet, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    amount = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.action.title()} for Bet {self.bet.id}"

from django.db import models

class Trade(models.Model):
    symbol = models.CharField(max_length=20)
    side = models.CharField(max_length=10) # BUY or SELL
    quantity = models.DecimalField(max_digits=20, decimal_places=8)
    price = models.DecimalField(max_digits=20, decimal_places=8)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.side} {self.quantity} {self.symbol} @ {self.price}"

class TradingSignal(models.Model):
    symbol = models.CharField(max_length=20)
    signal_type = models.CharField(max_length=10) # BUY, SELL, HOLD
    confidence = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.signal_type} {self.symbol} ({self.confidence}%)"

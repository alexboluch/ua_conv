from django.db import models


class Currency(models.Model):
    code = models.IntegerField(unique=True)
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.code}) - {'Active' if self.is_active else 'Inactive'}"


class ExchangeRate(models.Model):
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE, related_name='rates')
    rate_buy = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    rate_sell = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    rate_cross = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    date_fetched = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_fetched']

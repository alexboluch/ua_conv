import factory
from api.models import Currency, ExchangeRate
from django.utils import timezone


class CurrencyFactory(factory.django.DjangoModelFactory):
    code = factory.Sequence(lambda n: 800 + n)
    name = factory.Sequence(lambda n: f"Currency {n}")
    is_active = True

    class Meta:
        model = Currency


class ExchangeRateFactory(factory.django.DjangoModelFactory):
    currency = factory.SubFactory(CurrencyFactory)
    rate_buy = 40.0
    rate_sell = 41.0
    date_fetched = factory.LazyFunction(timezone.now)

    class Meta:
        model = ExchangeRate

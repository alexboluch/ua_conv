import requests
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import Currency, ExchangeRate


@shared_task
def fetch_monobank_rates():
    url = "https://api.monobank.ua/bank/currency"
    try:
        response = requests.get(url, timeout=10)

        if response.status_code == 429:
            return "Monobank API: Too Many Requests (429). Чекаємо хвилину..."

        if response.status_code != 200:
            return f"Помилка Monobank API: статус {response.status_code}"

        data = response.json()
        if not isinstance(data, list):
            return f"Очікувався список, отримано: {type(data)}"

        active_currencies = Currency.objects.filter(is_active=True)
        codes = {c.code: c for c in active_currencies}

        count = 0
        now = timezone.now()

        for item in data:
            currency_code_a = item.get('currencyCodeA')
            currency_code_b = item.get('currencyCodeB')

            if currency_code_a in codes and currency_code_b == 980:
                currency = codes[currency_code_a]
                rate_buy = item.get('rateBuy')
                rate_sell = item.get('rateSell')
                rate_cross = item.get('rateCross')

                last_rate = ExchangeRate.objects.filter(currency=currency).order_by('-date_fetched').first()

                is_changed = (
                    not last_rate or
                    last_rate.rate_buy != rate_buy or
                    last_rate.rate_sell != rate_sell or
                    last_rate.rate_cross != rate_cross
                )

                is_stale = last_rate and (now - last_rate.date_fetched > timedelta(hours=24))

                if is_changed or is_stale:
                    ExchangeRate.objects.create(
                        currency=currency,
                        rate_buy=rate_buy,
                        rate_sell=rate_sell,
                        rate_cross=rate_cross
                    )
                    count += 1
        return f"Додано нових/планових курсів: {count}"

    except Exception as e:
        return f"Критична помилка: {str(e)}"

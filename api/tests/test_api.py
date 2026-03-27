import pytest
from django.urls import reverse
from rest_framework import status
from .factories import CurrencyFactory, ExchangeRateFactory
from django.utils import timezone
from datetime import timedelta


@pytest.mark.django_db
class TestCurrencyAPI:

    def test_latest_rates_public(self, api_client):
        cur = CurrencyFactory(is_active=True)
        ExchangeRateFactory(currency=cur)
        url = reverse('rate-latest-rates')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) > 0

    def test_toggle_monitoring_unauthorized(self, api_client):
        cur = CurrencyFactory(is_active=True)
        url = reverse('currency-toggle-monitoring', kwargs={'pk': cur.pk})
        response = api_client.post(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_toggle_monitoring_authorized(self, admin_client, active_currency):
        url = reverse('currency-toggle-monitoring', kwargs={'pk': active_currency.pk})
        response = admin_client.post(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['is_active'] is False

    def test_history_with_dates(self, api_client):
        cur = CurrencyFactory(code=840)
        now = timezone.now()
        ExchangeRateFactory(currency=cur, date_fetched=now - timedelta(days=1))
        url = reverse('rate-history', kwargs={'currency_code': 840})
        start_date = (now - timedelta(hours=12)).isoformat()
        response = api_client.get(f"{url}?start_date={start_date}")
        assert response.status_code == 200
        assert len(response.data) == 0


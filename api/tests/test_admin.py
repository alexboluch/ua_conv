import pytest
from django.urls import reverse
from api.tests.factories import CurrencyFactory, ExchangeRateFactory


@pytest.mark.django_db
def test_admin_export_csv(admin_client):
    cur = CurrencyFactory(name="USD", code=840, is_active=True)
    ExchangeRateFactory(currency=cur, rate_buy=40.0)
    url = reverse('admin:api_currency_changelist')
    data = {
        'action': 'export_currencies_to_csv',
        '_selected_action': [cur.pk],
    }
    response = admin_client.post(url, data)
    assert response.status_code == 200
    assert response['Content-Type'] == 'text/csv; charset=utf-16'
    assert b'USD' in response.content
    assert b'40.0' in response.content


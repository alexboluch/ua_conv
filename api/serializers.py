from rest_framework import serializers
from .models import Currency, ExchangeRate


class CurrencySerializer(serializers.ModelSerializer):
    class Meta:
        model = Currency
        fields = ['id', 'code', 'name', 'is_active']
        read_only_fields = ['id', 'code', 'name']


class ExchangeRateSerializer(serializers.ModelSerializer):
    currency_name = serializers.CharField(source='currency.name', read_only=True)

    class Meta:
        model = ExchangeRate
        fields = ['currency_name', 'rate_buy', 'rate_sell', 'rate_cross', 'date_fetched']


class HistoryQuerySerializer(serializers.Serializer):
    start_date = serializers.DateTimeField(required=False)
    end_date = serializers.DateTimeField(required=False)


    def validate(self, data):
        if data.get('start_date') and data.get('end_date'):
            if data['start_date'] > data['end_date']:
                raise serializers.ValidationError("Дата початку не може бути пізніше дати кінця")
        return data


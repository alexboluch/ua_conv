from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema, OpenApiParameter
from .models import Currency, ExchangeRate
from .serializers import (
    CurrencySerializer,
    ExchangeRateSerializer,
    HistoryQuerySerializer
)


class CurrencyViewSet(viewsets.ModelViewSet):

    queryset = Currency.objects.all()
    serializer_class = CurrencySerializer

    @action(detail=False, methods=['get'], url_path='available')
    def available_to_track(self, request):
        available = self.queryset.filter(is_active=False)
        serializer = self.get_serializer(available, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='toggle')
    def toggle_monitoring(self, request, pk=None):
        currency = self.get_object()
        currency.is_active = not currency.is_active
        currency.save()
        return Response({
            'status': 'success',
            'is_active': currency.is_active,
            'message': f'Моніторинг для {currency.name} {"увімкнено" if currency.is_active else "вимкнено"}'
        })


class RateViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExchangeRate.objects.all()
    serializer_class = ExchangeRateSerializer

    @action(detail=False, methods=['get'], url_path='latest')
    def latest_rates(self, request):
        active_currencies = Currency.objects.filter(is_active=True)
        latest_rates = []
        for currency in active_currencies:
            rate = currency.rates.first()
            if rate:
                latest_rates.append(rate)

        serializer = self.get_serializer(latest_rates, many=True)
        return Response(serializer.data)

    @extend_schema(parameters=[
        OpenApiParameter("start_date", type=str, description="2026-03-01T00:00:00Z"),
        OpenApiParameter("end_date", type=str, description="2026-03-27T23:59:59Z")])
    @action(detail=False, methods=['get'], url_path=r'history/(?P<currency_code>\d+)')
    def history(self, request, currency_code=None):
        query_serializer = HistoryQuerySerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)
        data = query_serializer.validated_data
        try:
            currency = Currency.objects.get(code=currency_code)
        except Currency.DoesNotExist:
            return Response({"error": "Не знайдено"}, status=status.HTTP_404_NOT_FOUND)

        rates = ExchangeRate.objects.filter(currency=currency).order_by('-date_fetched')

        if data.get('start_date'):
            rates = rates.filter(date_fetched__gte=data['start_date'])

        if data.get('end_date'):
            rates = rates.filter(date_fetched__lte=data['end_date'])

        serializer = self.get_serializer(rates, many=True)
        return Response(serializer.data)


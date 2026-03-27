import csv
from django.http import HttpResponse
from django.contrib import admin
from .models import Currency, ExchangeRate


@admin.action(description="Експортувати вибрані валюти в CSV")
def export_currencies_to_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv; charset=utf-16')
    response['Content-Disposition'] = 'attachment; filename="currency_rates.csv"'
    writer = csv.writer(response, delimiter='\t')
    writer.writerow(['Код', 'Назва', 'Купівля', 'Продаж', 'Крос-курс', 'Дата оновлення'])

    for currency in queryset:
        rate = currency.rates.order_by('-date_fetched').first()
        writer.writerow([
            currency.code,
            currency.name,
            rate.rate_buy if rate and rate.rate_buy else '-',
            rate.rate_sell if rate and rate.rate_sell else '-',
            rate.rate_cross if rate and rate.rate_cross else '-',
            rate.date_fetched.strftime('%Y-%m-%d %H:%M:%S') if rate else 'Немає даних'
        ])

    return response


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'is_active', 'get_latest_rate')
    list_filter = ('is_active',)
    search_fields = ('name', 'code')
    actions = [export_currencies_to_csv]

    @admin.display(description='Поточний курс (Buy/Sell)')
    def get_latest_rate(self, obj):
        rate = obj.rates.first()
        if rate:
            if rate.rate_cross:
                return f"Cross: {rate.rate_cross}"
            return f"B: {rate.rate_buy} / S: {rate.rate_sell}"
        return "-"


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ('currency', 'rate_buy', 'rate_sell', 'rate_cross', 'date_fetched')
    list_filter = ('currency', 'date_fetched')
    readonly_fields = ('currency', 'rate_buy', 'rate_sell', 'rate_cross', 'date_fetched')

import requests
import pycountry
from django.core.management.base import BaseCommand
from api.models import Currency


class Command(BaseCommand):
    help = 'Динамічно отримує назви валют та наповнює базу'

    def handle(self, *args, **options):
        url = "https://api.monobank.ua/bank/currency"

        DEFAULT_ACTIVE_CODES = {
            840: "USD",
            978: "EUR",
            826: "GBP",
            980: "UAH",
        }

        self.stdout.write("Запит до Monobank API")
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            unique_codes = {item['currencyCodeA'] for item in data}

            self.stdout.write(f"Знайдено {len(unique_codes)} валют")

            for code in unique_codes:
                formatted_code = f"{code:03}"
                currency_info = pycountry.currencies.get(numeric=formatted_code)

                if currency_info:
                    name = currency_info.alpha_3
                else:
                    name = code

                obj, created = Currency.objects.get_or_create(
                    code=code,
                    defaults={
                        'name': name,
                        'is_active': code in DEFAULT_ACTIVE_CODES
                    }
                )

                if created:
                    self.stdout.write(f"Додано: {name} - ({code})")

            self.stdout.write(self.style.SUCCESS("База валют успішно оновлена"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Помилка: {e}"))

# Currency Tracker

Сервіс для автоматичного моніторингу курсів валют через API Monobank. Система відстежує зміни, зберігає історію (без дублікатів) та надає REST API для інтеграції.

## Технології
* **Backend:** Django 5.0, DRF
* **Async Tasks:** Celery
* **Database:** PostgreSQL
* **DevOps:** Docker, Docker Compose
* **Documentation:** Swagger (drf-spectacular)

---

## Швидкий запуск

### 1. Налаштування оточення
Створи файл `.env` у корені проекту та додай наступні змінні:

```env
# Django settings
DEBUG=True
SECRET_KEY=django_secret_key
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,web

# Django admin
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=admin@admin.admin
DJANGO_SUPERUSER_PASSWORD=admin_password

# PostgreSQL settings
POSTGRES_DB=currency_db
POSTGRES_USER=bd_username
POSTGRES_PASSWORD=bd_password
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Redis & Celery
CELERY_BROKER=redis://redis:6379/0
CELERY_BACKEND=redis://redis:6379/0
```

### 2. Запуск контейнерів
Потрібно виконати команду. База та суперюзер створиться автоматично.
```
docker-compose up --build
```

## Детальний опис API

Всі запити за замовчуванням повертають дані у форматі JSON.
Документація Swagger: `http://localhost:8000/api/docs/swagger/`

### 1. Курси валют

| Метод | Ендпоїнт | Опис |
| :--- | :--- | :--- |
| **GET** | `/api/rates/latest/` | Повертає останні актуальні курси для всіх валют, що мають статус `is_active=True`. |
| **GET** | `/api/rates/history/{code}/` | Повертає історію змін курсу для конкретної валюти за її ISO кодом (напр. 840, 978). |

**Параметри для історії (`/history/{code}/`):**
* `start_date` (ISO 8601) — Початкова дата (напр. `2026-03-01T00:00:00Z`).
* `end_date` (ISO 8601) — Кінцева дата (напр. `2026-03-27T23:59:59Z`).

*Приклад запиту:*
`GET /api/rates/history/840/?start_date=2026-03-20T12:00:00`

---

### 2. Керування валютами

| Метод | Ендпоїнт | Опис |
| :--- | :--- | :--- |
| **GET** | `/api/currencies/` | Список усіх валют у системі (код, назва, статус моніторингу). |
| **GET** | `/api/currencies/available/` | Список тільки тих валют, які наразі **не відстежуються** (`is_active=False`). |
| **POST** | `/api/currencies/{id}/toggle/` | Змінює статус моніторингу (`is_active`) на протилежний для валюти за її внутрішнім ID. |

## Експорт даних у CSV

Проект підтримує зручне вивантаження актуальних курсів безпосередньо через інтерфейс адміністратора.

### Як зробити експорт:
1. Перейдіть до адмін-панелі: `http://localhost:8000/admin/api/currency/`
2. Оберіть галочками валюти, які вас цікавлять.
3. У випадаючому списку **"Action"** (над таблицею) оберіть: 
   `Експортувати вибрані валюти в CSV`.
4. Натисніть кнопку **"Go"**.

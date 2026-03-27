#!/bin/bash
set -e

while ! nc -z db 5432; do
  sleep 0.5
done

if [[ "$*" == *"manage.py runserver"* ]]; then
    echo "WEB CONTAINER: generating migrations"
    python manage.py makemigrations api --noinput

    echo "WEB CONTAINER: applying migrations"
    python manage.py migrate --noinput

    echo "WEB CONTAINER: creating superuser"
    python manage.py createsuperuser --noinput || echo "Superuser already exists"

    echo "WEB CONTAINER: running setup_monobank"
    python manage.py setup_monobank
else
    echo "OTHER CONTAINER (celery)"
    sleep 5
fi

echo "EXECUTE COMMAND: $@"
exec "$@"
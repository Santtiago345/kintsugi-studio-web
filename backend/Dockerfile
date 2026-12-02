FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Build static assets (Django admin, DRF) into the image.
RUN SECRET_KEY=build-only DEBUG=True python manage.py collectstatic --noinput

EXPOSE 8000

# Migrations and first-run bootstrap (roles + catalog + optional superuser).
# `--if-empty` never overwrites existing catalog data.
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py bootstrap --if-empty && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers ${WEB_CONCURRENCY:-3} --timeout 60"]


FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV DJANGO_SETTINGS_MODULE=config.settings.production

WORKDIR /app

# Install PostgreSQL client libraries and build dependencies.
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies.
COPY requirements/base.txt requirements/base.txt
COPY requirements/production.txt requirements/production.txt

RUN python -m pip install --upgrade pip \
    && pip install -r requirements/production.txt

# Copy project files.
COPY . .

# Create runtime directories and set script permissions.
RUN mkdir -p /app/staticfiles /app/media /app/backups \
    && chmod +x /app/scripts/*.sh

EXPOSE 8000

ENTRYPOINT ["/app/scripts/entrypoint.sh"]

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]

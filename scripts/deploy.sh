#!/bin/bash

set -Eeuo pipefail

PROJECT_DIR="${PROJECT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings.production}"

echo "Starting Recruitment ATS deployment..."

cd "$PROJECT_DIR"

# Activate virtual environment if available
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
fi

# Install production dependencies
echo "Installing dependencies..."
python -m pip install --upgrade pip
python -m pip install -r requirements/production.txt

# Verify environment configuration
if [ ! -f ".env" ]; then
    echo "ERROR: .env file not found."
    exit 1
fi

# Run Django checks
echo "Checking Django configuration..."
python manage.py check --deploy

# Apply database migrations
echo "Applying database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Deployment preparation completed successfully."
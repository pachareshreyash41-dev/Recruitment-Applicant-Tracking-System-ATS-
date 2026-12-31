#!/bin/bash

set -Eeuo pipefail

echo "Starting Recruitment ATS container..."

# Wait for database when configured
if [ "${WAIT_FOR_DB:-true}" = "true" ]; then
    /app/scripts/wait_for_db.sh
fi

# Apply database migrations
echo "Applying database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Start application process
echo "Starting application..."

exec "$@"
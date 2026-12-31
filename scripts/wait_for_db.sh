#!/bin/bash

set -Eeuo pipefail

DB_HOST="${DB_HOST:-db}"
DB_PORT="${DB_PORT:-5432}"

MAX_RETRIES="${DB_MAX_RETRIES:-30}"
RETRY_INTERVAL="${DB_RETRY_INTERVAL:-2}"

echo "Waiting for PostgreSQL at ${DB_HOST}:${DB_PORT}..."

for ((i=1; i<=MAX_RETRIES; i++)); do

    if python -c "
import os
import socket

host = os.getenv('DB_HOST', 'db')
port = int(os.getenv('DB_PORT', '5432'))

with socket.create_connection((host, port), timeout=3):
    pass
"; then
        echo "Database is available."
        exit 0
    fi

    echo "Database unavailable. Attempt ${i}/${MAX_RETRIES}..."

    sleep "$RETRY_INTERVAL"

done

echo "ERROR: Database connection timed out."
exit 1
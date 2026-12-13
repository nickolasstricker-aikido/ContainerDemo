#!/bin/sh
set -e
echo "Starting aikido-container-demo on port ${PORT:-8000}"
exec python /app/app.py

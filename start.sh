#!/usr/bin/env bash
set -o errexit

# Start Celery worker in the background
celery -A config worker -l info &

# Start Django app in the foreground
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
#!/usr/bin/env bash
set -o errexit

# Start Django app in the foreground
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
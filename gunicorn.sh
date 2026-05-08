#!/bin/bash
# Gunicorn startup script for production deployment
# Place this in your project root and make it executable: chmod +x gunicorn.sh

set -e

NAME="rotra_app"
DIR=/var/www/rotra_app-main
USER=www-data
GROUP=www-data
WORKERS=4
WORKER_CLASS="sync"
WORKER_CONNECTIONS=100
BIND="127.0.0.1:8000"
DJANGO_SETTINGS_MODULE="rotra_logistics.settings"
DJANGO_WSGI_MODULE="rotra_logistics.wsgi"

echo "Starting $NAME..."

cd $DIR
source .venv/bin/activate

export DJANGO_SETTINGS_MODULE=$DJANGO_SETTINGS_MODULE
export PYTHONUNBUFFERED=1

exec gunicorn ${DJANGO_WSGI_MODULE}:application \
  --name $NAME \
  --workers $WORKERS \
  --worker-class $WORKER_CLASS \
  --worker-connections $WORKER_CONNECTIONS \
  --bind $BIND \
  --log-level info \
  --access-logfile /var/log/gunicorn/access.log \
  --error-logfile /var/log/gunicorn/error.log \
  --timeout 60 \
  --keep-alive 5 \
  --max-requests 1000 \
  --max-requests-jitter 100

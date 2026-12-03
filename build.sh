#!/usr/bin/env bash
# Build command for Render (and other Linux Django hosts).
set -o errexit

python -m pip install --upgrade pip
pip install -r requirements.txt

python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py seed_products --if-empty
python manage.py ensure_superuser

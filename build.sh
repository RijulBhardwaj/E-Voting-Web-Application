#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
DJANGO_COLLECTSTATIC=1 python manage.py collectstatic --no-input
python manage.py migrate --no-input

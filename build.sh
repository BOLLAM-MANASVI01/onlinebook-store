#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

cd OnlineBookStore
python manage.py collectstatic --no-input
python manage.py migrate

.PHONY: run migrate makemigrations test shell worker lint fmt

# Запуск dev-сервера
run:
	python manage.py runserver 0.0.0.0:8000

# Миграции
migrate:
	python manage.py migrate

makemigrations:
	python manage.py makemigrations

# Тесты
test:
	python manage.py test

# Django shell
shell:
	python manage.py shell

# Celery worker (актуально, если отключить eager-режим)
worker:
	celery -A payout_service worker -l info

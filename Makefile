.PHONY: install run migrate worker test lint up down

install:
	poetry install

run:
	poetry run python manage.py runserver 0.0.0.0:8000

migrate:
	poetry run python manage.py migrate

worker:
	poetry run celery -A config worker -l INFO

test:
	poetry run pytest -q

lint:
	poetry run ruff check .

up:
	docker compose up --build

down:
	docker compose down -v

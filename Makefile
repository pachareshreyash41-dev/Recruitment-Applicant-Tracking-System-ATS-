
.PHONY: help install run migrate makemigrations check test coverage lint format clean docker-build docker-up docker-down createsuperuser

help:
	@echo "Recruitment ATS - Available Commands"
	@echo "install          Install development and test dependencies"
	@echo "run              Start Django development server"
	@echo "migrate          Apply database migrations"
	@echo "makemigrations   Create database migrations"
	@echo "check            Run Django system checks"
	@echo "test             Run automated tests"
	@echo "coverage         Run tests with coverage"
	@echo "lint             Run code quality checks"
	@echo "format           Format Python code"
	@echo "createsuperuser  Create Django administrator"
	@echo "docker-build     Build Docker images"
	@echo "docker-up        Start Docker containers"
	@echo "docker-down      Stop Docker containers"
	@echo "clean            Remove temporary Python files"

install:
	python -m pip install --upgrade pip
	pip install -r requirements/test.txt

run:
	python manage.py runserver

migrate:
	python manage.py migrate

makemigrations:
	python manage.py makemigrations

check:
	python manage.py check
	python -m pip check

test:
	pytest -v

coverage:
	pytest --cov=apps --cov-report=term-missing --cov-report=html

lint:
	black --check .
	isort --check-only .
	flake8 .

format:
	black .
	isort .

createsuperuser:
	python manage.py createsuperuser

docker-build:
	docker compose build

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

clean:
	python -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').rglob('__pycache__')]"

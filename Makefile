.PHONY: help venv install run dev test fixtures lint clean

help:
	@echo "Usage: make <command>"
	@echo ""
	@echo "Commands:"
	@echo "  venv       Create virtual environment and install dependencies"
	@echo "  install    Install/update dependencies only"
	@echo "  run        Start the app with uvicorn"
	@echo "  dev        Start the app in development mode (auto-reload)"
	@echo "  test       Run all tests"
	@echo "  test-verbose  Run all tests with verbose output"
	@echo "  fixtures   Regenerate test PDF fixtures"
	@echo "  lint       Check code with ruff"
	@echo "  clean      Remove cache and build artifacts"

venv:
	python -m venv .venv
	.venv\Scripts\activate && pip install -r requirements.txt
	.venv\Scripts\activate && pip install fpdf2 pypdf Pillow

install:
	pip install -r requirements.txt

run:
	uvicorn run:app

dev:
	uvicorn run:app --reload

test:
	python -m pytest tests/ -v

test-verbose:
	python -m pytest tests/ -vv --tb=short

fixtures:
	python tests/generate_fixtures.py

lint:
	python -m ruff check .

clean:
	if exist .pytest_cache rmdir /s /q .pytest_cache
	if exist __pycache__ rmdir /s /q __pycache__
	if exist app\__pycache__ rmdir /s /q app\__pycache__
	if exist app\extractors\__pycache__ rmdir /s /q app\extractors\__pycache__
	if exist app\routes\__pycache__ rmdir /s /q app\routes\__pycache__
	if exist app\services\__pycache__ rmdir /s /q app\services\__pycache__
	if exist tests\__pycache__ rmdir /s /q tests\__pycache__

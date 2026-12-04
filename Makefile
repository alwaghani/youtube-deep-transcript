.PHONY: help install install-dev test lint format typecheck check build clean

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

install: ## Install the package
	python3 -m pip install .

install-dev: ## Install the package with development dependencies
	python3 -m pip install -e ".[dev]"
	pre-commit install

test: ## Run the test suite with coverage
	pytest --cov --cov-report=term-missing

lint: ## Check code style and lint rules
	ruff check .
	ruff format --check .

format: ## Auto-fix lint issues and format code
	ruff check --fix .
	ruff format .

typecheck: ## Run static type checking
	mypy

check: lint typecheck test ## Run every quality gate

build: ## Build sdist and wheel
	python3 -m pip install build
	python3 -m build

clean: ## Remove caches and build artifacts
	rm -rf .pytest_cache .mypy_cache .ruff_cache .coverage htmlcov dist build
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

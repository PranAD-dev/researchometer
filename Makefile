.DEFAULT_GOAL := help
.PHONY: help install api worker web test lint fmt up down logs

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

install: ## Install backend + frontend deps
	cd backend && python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"
	cd frontend && npm install

api: ## Run the FastAPI dev server
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --port 8000

worker: ## Run the Celery worker
	cd backend && . .venv/bin/activate && celery -A app.celery_app.celery worker --loglevel=info

web: ## Run the Vite dev server
	cd frontend && npm run dev

test: ## Run backend tests
	cd backend && . .venv/bin/activate && pytest -q

lint: ## Lint the backend
	cd backend && . .venv/bin/activate && ruff check app tests

fmt: ## Format the backend
	cd backend && . .venv/bin/activate && ruff format app tests

up: ## Start the full stack with docker compose
	docker compose up --build

down: ## Stop the stack
	docker compose down -v

logs: ## Tail docker compose logs
	docker compose logs -f

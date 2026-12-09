.PHONY: help setup up down test backend-test frontend-build lint fmt

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Install backend and frontend dependencies
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

up: ## Start all services with Docker Compose
	docker compose -f infra/docker-compose.yml up -d

down: ## Stop Docker Compose services
	docker compose -f infra/docker-compose.yml down

backend-test: ## Run backend test suite
	cd backend && pytest

frontend-build: ## Build frontend for production
	cd frontend && npm run build

lint: ## Run backend linting
	cd backend && ruff check . || true

fmt: ## Format backend code
	cd backend && ruff format . || true

# Makefile for Access Gate Service

.PHONY: help build up down restart logs test clean

help: ## Show this help message
	@echo "Access Gate Service - Available commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: ## Build Docker image
	docker compose build

up: ## Start service (foreground)
	docker compose up

up-d: ## Start service (background)
	docker compose up -d

down: ## Stop service
	docker compose down

restart: ## Restart service
	docker compose restart

logs: ## View logs (follow)
	docker compose logs -f

ps: ## Show running containers
	docker compose ps

health: ## Check service health
	@curl -s http://localhost:8000/health | jq .

test: ## Run API tests (requires service running)
	@echo "Testing health endpoint..."
	@curl -s http://localhost:8000/health
	@echo "\nTesting access check..."
	@curl -s -X POST http://localhost:8000/access/check \
		-H "Content-Type: application/json" \
		-d '{"cardId":"04:A1:B2:C3:D4:03","gateId":"gate-a"}' | jq .

clean: ## Clean up containers and volumes
	docker compose down -v
	docker system prune -f

rebuild: ## Rebuild and restart
	docker compose down
	docker compose up -d --build --force-recreate

shell: ## Open shell in container
	docker compose exec access-gate bash

env: ## Create .env from template
	cp .env.example .env
	@echo ".env file created. Please edit with your credentials."

install: ## Install dependencies locally (for development)
	pip install -r requirements.txt

run-local: ## Run locally without Docker
	uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

format: ## Format code with black
	black src/

lint: ## Lint code with flake8
	flake8 src/

.DEFAULT_GOAL := help

.PHONY: up down logs init-db eval reindex test lint format help

up: ## Build and start all Docker Compose services
	docker compose up --build

down: ## Stop and remove Docker Compose services
	docker compose down

logs: ## Follow Docker Compose logs
	docker compose logs -f

init-db: ## Initialize PostgreSQL tables
	python backend/scripts/init_db.py

eval: ## Run the RAGAS evaluation suite
	python backend/scripts/run_evaluation.py

reindex: ## Reindex documents whose MD5 hash changed
	curl -X POST http://localhost:8000/reindex

test: ## Run backend tests with pytest
	pytest backend/tests/ -v

lint: ## Lint backend code with Ruff
	ruff check backend/

format: ## Format backend code with Ruff
	ruff format backend/

help: ## Show available Make targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "%-12s %s\n", $$1, $$2}'

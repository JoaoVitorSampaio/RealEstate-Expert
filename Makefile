.DEFAULT_GOAL := help
.PHONY: help up down nuke seed index-docs demo test test-graph lint

help:  ## List available targets
	@echo "RealEstate Expert - available targets:"
	@echo "  make up          - start the stack (implemented in phase 4)"
	@echo "  make down        - stop the stack (implemented in phase 4)"
	@echo "  make nuke        - stop and remove volumes (implemented in phase 4)"
	@echo "  make seed        - load graph schema + data (implemented in phase 4)"
	@echo "  make index-docs  - chunk + embed documents to Chroma (implemented in phase 4)"
	@echo "  make demo        - up + seed + index-docs (implemented in phase 4)"
	@echo "  make test        - run unit tests (pytest)"
	@echo "  make test-graph  - run graph tests, needs the stack (implemented in phase 4)"
	@echo "  make lint        - ruff check + format check + mypy"

up:  ## Start the stack
	@echo "implemented in phase 4 (docker-compose)"

down:  ## Stop the stack
	@echo "implemented in phase 4 (docker-compose)"

nuke:  ## Stop the stack and remove volumes
	@echo "implemented in phase 4 (docker-compose)"

seed:  ## Load graph schema, constraints, indexes and data
	@echo "implemented in phase 4 (needs Memgraph container + graph/*.cypher)"

index-docs:  ## Chunk, embed and persist documents to Chroma
	@echo "implemented in phase 4 (needs the running API)"

demo:  ## One-command bootstrap: up + seed + index-docs
	@echo "implemented in phase 4 (up + seed + index-docs)"

test:  ## Run the unit test suite
	pytest

test-graph:  ## Run graph tests (require the Memgraph stack)
	@echo "implemented in phase 4 (needs the docker stack up)"

lint:  ## Run ruff (lint + format check) and mypy
	ruff check .
	ruff format --check .
	mypy app

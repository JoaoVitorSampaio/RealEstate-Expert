.DEFAULT_GOAL := help
.PHONY: help up down nuke seed index-docs demo test test-graph lint

help:  ## List available targets
	@echo "RealEstate Expert - available targets:"
	@echo "  make up          - build + start the stack (docker compose up -d --build)"
	@echo "  make down        - stop the stack"
	@echo "  make nuke        - stop the stack and remove volumes (data loss)"
	@echo "  make seed        - apply graph/{constraints,indexes,load}.cypher via mgconsole"
	@echo "  make index-docs  - chunk + embed the RAG documents into Chroma (needs the API)"
	@echo "  make demo        - one-command bootstrap: up + seed + index-docs"
	@echo "  make test        - run the unit test suite (pytest, host)"
	@echo "  make test-graph  - run graph-marked tests (require the running stack)"
	@echo "  make lint        - ruff check + format check + mypy"

up:  ## Build and start the stack in the background
	docker compose up -d --build

down:  ## Stop the stack (keeps volumes)
	docker compose down

nuke:  ## Stop the stack and remove named volumes (memgraph_data, chroma_data)
	docker compose down -v

# Seed order is fixed (Doc 04 §5): constraints -> indexes -> load. Files are piped from the
# host into mgconsole inside the running memgraph container. Requires the graph/*.cypher files
# (Phase 3 / issue #4) and `make up` beforehand.
seed:  ## Load graph schema, constraints, indexes and data into Memgraph
	@for f in constraints indexes load; do \
		if [ ! -f graph/$$f.cypher ]; then \
			echo "ERRO: graph/$$f.cypher ausente (Fase 3 / issue #4 ainda nao entregou o schema)."; \
			exit 1; \
		fi; \
		echo ">> aplicando graph/$$f.cypher"; \
		docker compose exec -T memgraph mgconsole < graph/$$f.cypher || exit 1; \
	done
	@echo "Seed concluido."

index-docs:  ## Chunk, embed and persist the RAG documents to Chroma (via the API)
	curl -fsS -X POST http://localhost:8000/ingest/documents

demo:  ## Clean-clone bootstrap (requirement R4): up + seed + index-docs
	$(MAKE) up
	$(MAKE) seed
	$(MAKE) index-docs

test:  ## Run the unit test suite on the host
	pytest

# `-m graph` on the CLI overrides the default exclusion in pyproject addopts.
test-graph:  ## Run graph-marked tests (require the Memgraph stack to be up)
	pytest -m graph

lint:  ## Run ruff (lint + format check) and mypy
	ruff check .
	ruff format --check .
	mypy app

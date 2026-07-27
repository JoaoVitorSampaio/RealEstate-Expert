# RealEstate Expert

> A Graph-First Expert System for real estate recommendation in João Pessoa, PB — Knowledge Graph (Memgraph/Cypher) + GraphRAG + Document RAG (Chroma) + LLM, orchestrated with LangGraph, served by FastAPI, demoed via Streamlit.

**Status: specification & bootstrap phase.** No application code exists yet. This is a placeholder — the full README (quickstart, architecture diagram, configuration table, demo script pointers) is produced in `prompts/phase12.json` once the system is implemented, per `docs/12-deployment.md` §2.

## Start here

- [`CLAUDE.md`](CLAUDE.md) — persistent rules for any session working in this repository.
- [`docs/00-project-overview.md`](docs/00-project-overview.md) — the master specification kit (`docs/00`…`docs/13`), the single source of truth for this project.
- [`bootstrap/BOOTSTRAP_PROMPT.md`](bootstrap/BOOTSTRAP_PROMPT.md) — the bootstrap process producing requirements, engineering handbook, architecture views, GitHub organization and planning around the kit.
- [`prompts/`](prompts/) — the 12 implementation phases (`phase01.json`…`phase12.json`) that build the system once bootstrap is complete.
- [`docs/requirements/`](docs/requirements/) — requirements engineering (business goals, FR/NFR, use cases, traceability matrix, risks).

## Current state

Phase 2 (repository skeleton and tooling) is in place: the `app/` package tree, `pyproject.toml`, quality tooling (Ruff, Mypy, pre-commit), `Settings` and structured logging, `.env.example` and the `Makefile` stubs. Business logic (graph, RAG, agent, API, UI) is built by `prompts/phase03.json` onward, in order. The full README (quickstart, architecture diagram, configuration table, demo script pointers) is produced in `prompts/phase12.json`.

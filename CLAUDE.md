# CLAUDE.md — RealEstate Expert System

Persistent rules for every Claude Code session in this repository. These rules apply to bootstrap (documentation) sessions AND future implementation sessions.

## What this project is

A **Graph-First Expert System** for real estate recommendation (João Pessoa-PB): Knowledge Graph (Memgraph/Cypher) + GraphRAG + Document RAG (Chroma) + LLM, orchestrated with LangGraph, served by FastAPI, demoed via Streamlit. Academic project (UFPB Expert Systems course) built to professional standards.

**It is NOT a chatbot.** The pipeline is always:
`Question → Intent → KG Retrieval → Expansion → (Documents) → Context Builder → LLM → Grounded Answer`.
The LLM never answers from its own knowledge. Never implement `Question → LLM → Answer`.

**No ML price prediction** in scope. The future ML service integrates through the `EvidenceSource` port (docs/00 §6.4) — keep that seam intact.

## Source of truth (in order of precedence)

1. `docs/00` … `docs/12` — master specification (lowest number wins on conflict)
2. `docs/13-diagrams.md` — diagrams, Mermaid inline (there is no `docs/diagrams/` directory; it was never created)
3. `docs/adr/` — accepted ADRs (001–006 reserved: Trilha B, amenities-as-nodes, template-first Cypher, KG-over-documents on conflict, EvidenceSource seam, embedded Chroma)
4. `docs/handbook/`, `docs/requirements/` — bootstrap artifacts

> **Retired artifacts** (all in the git history, none on disk): the per-phase scope specs (`prompts/phase01–12.json`, `_global.json`) and the bootstrap planning set (`project/backlog|epics|issues|milestones|sprints.md`) were removed after all 12 implementation phases shipped. Work is now issue-driven. Docs 00–12 and `docs/requirements/` still cite `prompts/phaseNN.json` — read those as historical record, not as files to open. Only `project/branching-and-releases.md` remains live.

`docs/README.md` is the index of the whole documentation tree — start there when unsure where something lives.

Disagree with a spec? Write a `proposed` ADR and flag it. **Never silently rewrite approved documents.**

## Hard engineering rules

- Clean Architecture + DIP: application code depends on ports (`GraphRepository`, `DocumentRetriever`, `LLMClient`, `EvidenceSource`). Driver/SDK imports only inside their adapters: `neo4j|gqlalchemy` → `app/graph/repository.py`; `chromadb` → `app/rag/`; vendor SDKs → `app/llm/`. UI talks HTTP only.
- Adapters are instantiated only in `app/api/dependencies.py` (composition root).
- Python 3.12, full typing, Pydantic v2, Ruff + Mypy clean. Only dependencies listed in docs/00 §5.
- All config via pydantic-settings/.env. No hardcoded secrets, URIs, model names.
- LLM prompts are versioned files in `app/prompts/` — never inline strings.
- All user-facing text in Portuguese (pt-BR); code, identifiers and docs in English (ubiquitous-language table: docs/01 §2).
- Cypher: parameterized always ($params, never string interpolation of user text), read-only in retrieval, LIMIT always; templates centralized in `app/graph/templates.py` — no duplicated Cypher elsewhere.
- Every retrieval answer must be groundable: entities/relationships cited (E#/R#/D#), confidence Alto/Médio/Baixo per the rubric (docs/08 §4, downgrade-only).
- Each phase ships unit tests; safety-critical suites (Cypher validator, answer validator) must stay exhaustive (docs/11 §2).
- No placeholder/dead/TODO code. No scope creep beyond the current phase/issue.

## Workflow

- One issue per session/PR; read the relevant spec docs (docs/00–12) fully before editing. (All 12 implementation phases are complete.)
- Conventional Commits; branch names per `project/branching-and-releases.md`.
- Finish every session with a concise handoff report (what changed, what's left, how to verify).
- Schema changes to the Knowledge Graph require, in the same PR: `graph/*.cypher` + docs/03 + diagram 04 updates.

## Commands

- `make demo` — full bootstrap (up + seed + index-docs)
- `make seed` / `make index-docs`
- `make test` (unit+architecture, no Docker) / `make test-graph` (needs stack)
- `ruff check . && mypy app`

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).

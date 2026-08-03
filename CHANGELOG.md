# Changelog

All notable changes to this project are documented here. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project adheres to [Semantic Versioning](https://semver.org/). Commit conventions: [Conventional Commits](https://www.conventionalcommits.org/) (see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`project/branching-and-releases.md`](project/branching-and-releases.md)).

## [Unreleased]

_Nothing pending._

---

## [1.0-demo] - 2026-08-02

Final graded delivery: the complete Graph-First Expert System, reproducible via `make demo`. All 12 implementation phases (M2–M12) are merged. The pipeline is `Question → Intent → KG Retrieval → Expansion → (Documents) → Context Builder → LLM → Grounded Answer` — the LLM never answers from its own knowledge.

### Added

- **Application skeleton & Clean Architecture** (`app/`): domain-driven package layout with strict Dependency Inversion — application code depends on ports, driver/SDK imports live only inside their adapters, and adapters are wired exclusively in the composition root (`app/api/dependencies.py`).
- **Data-access ports** (`app/repositories/ports.py`): `GraphRepository`, `DocumentRetriever`, `LLMClient`, and the `EvidenceSource` seam (docs/00 §6.4) kept intact for a future ML service. In-memory fakes back the contract tests.
- **Knowledge Graph** (Memgraph/Cypher): schema (`schema_vN`), seed of 100 normalized João Pessoa properties plus personas, points-of-interest, financing profiles, and document nodes (`graph/*.cypher`, docs/03). Amenities modeled as nodes (ADR-002).
- **Graph retrieval** (`app/graph/`): centralized parameterized Cypher templates (`templates.py`), template-first Cypher generation (`cypher_generator.py`, ADR-003), a read-only/safety Cypher **validator** (`validator.py`), and a result **ranker** (`ranker.py`). All queries parameterized, read-only, and `LIMIT`-bounded.
- **Memgraph repository adapter** (`app/repositories/memgraph.py`): the `GraphRepository` implementation over the graph driver, isolated behind the port.
- **GraphRAG expansion** (docs/06): neighborhood expansion over retrieved entities to build grounded context, with KG-over-documents precedence on conflict (ADR-004).
- **Document RAG** (`app/rag/`, Chroma embedded — ADR-006): chunking, indexer, retriever, and query layers over the document corpus.
- **LLM adapters** (`app/llm/`): multi-provider clients (Anthropic, OpenAI, Gemini, Ollama) behind a common `LLMClient` port, selected by a `factory`, with retry/backoff resilience. Model names and providers are configuration, never hardcoded.
- **Versioned prompts** (`app/prompts/`): all LLM prompts as versioned files loaded via `app/utils/prompts.py` — no inline prompt strings.
- **Agent orchestration** (`app/agents/`): the LangGraph workflow (`workflow.py`), intent classification (`intent.py`), grounded answer parsing (`answer_parser.py`), and typed graph state (`state.py`). Enforces the fixed pipeline and the grounding contract (E#/R#/D# citations, confidence Alto/Médio/Baixo, downgrade-only — docs/08 §4).
- **Services** (`app/services/`): `ask_service` (the ask pipeline), `ingestion_service` (document indexing), and `schema_service` (KG schema introspection).
- **FastAPI application** (`app/api/`, docs/09): routers, request/response schemas (`app/schemas/`), error handling, and correlation-id middleware. The UI talks HTTP only.
- **Streamlit UI** (`app/ui/`, docs/10): the demo front-end (`main.py`) consuming the API through `api_client.py` — no import of app internals.
- **Configuration & observability** (`app/utils/`): all settings via pydantic-settings/`.env`, structured JSON logging with correlation ids.
- **Container infrastructure** (Phase 4, docs/04): `docker-compose.yml` (Memgraph MAGE pinned, healthchecked; API and UI services), multi-stage non-root `docker/api.Dockerfile` and `docker/ui.Dockerfile`, `Makefile` targets (`demo`, `seed`, `index-docs`, `test`, `test-graph`), and `poetry.lock` for reproducible installs.
- **Data pipeline** (`scrap/`, `data/`): hardened resumable/parallel scrapers (Chaves na Mão), a free-text fallback extractor that recovers empty structured fields from listing descriptions, and the curated analytical dataset in `data/analytics/` feeding the `EvidenceSource` seam (physical-signature dedup, correlation analysis for feature curation).
- **Test suites** (docs/11): unit and architecture tests, with exhaustive safety-critical coverage of the Cypher validator and the answer validator.

### Notes

- Grading is on this tagged commit; there is no hosted environment (docs/requirements A-04). Reproduce with `make demo`.
- No ML price prediction is in scope; the ML service integrates later through the `EvidenceSource` port.

---

## [0.2.0] - 2026-07-26

### Added

- **Real property data** (ADR-009): 100 normalized real João Pessoa listings + `data/SOURCES.md`; the Chaves na Mão scraper and JSON→CSV normalizer.
- **Phase 2 skeleton:** directory tree and packages, `pyproject.toml` (deps, Ruff, Mypy, markers), pre-commit hooks, `Settings` via pydantic-settings, structured logging (structlog JSON + correlation id), and the `Makefile` targets from Doc 04 §5.
- **Data-access ports** (DIP seam): the port protocols with in-memory fakes and contract tests.
- **Developer experience:** Graphify knowledge-graph integration; sprint replanning for 4 parallel developers.

---

## [0.1-bootstrap] - 2026-07-23

### Added

- **Specification kit** (`docs/00`–`docs/13`): the master specification — domain, architecture, Knowledge Graph schema, GraphRAG/RAG pipelines, agent contract, API, frontend, testing, deployment, and the official Mermaid diagrams.
- **Bootstrap — Delivery A (Requirements):** `docs/requirements/` — business goals, functional/non-functional requirements, actors & personas, user stories, use cases, the R1–R8 traceability matrix, risk analysis, Definition of Ready/Done.
- **Bootstrap — Delivery B (Engineering Handbook):** `docs/handbook/` — SOFTWARE_ENGINEERING, CODING_STANDARDS, AI_ENGINEERING, PROMPT_GUIDE, GRAPH_MODELING_GUIDE, GRAPHRAG_GUIDE, TESTING_GUIDE.
- **Bootstrap — Delivery C (Architecture & ADRs):** `docs/architecture/` (C4 context/container/component-map, PATTERNS, ask-flow activity) and `docs/adr/` (ADR-001–006 formalized as Accepted, ADR-007 graph migrations Proposed, ADR-008 doc-language Accepted).
- **Bootstrap — Delivery D (GitHub Organization):** `.github/` issue forms (feature/bug/task/research), PR template, CODEOWNERS, labels reference; repository labels and milestones M1–M12 created.
- **Bootstrap — Delivery E (Planning & Community):** `project/` (milestones, epics, issues, backlog, sprints, branching-and-releases) and root community files (`ARCHITECTURE.md`, `ROADMAP.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, this changelog).
- `CONTRIBUTING.md` (branch strategy, Conventional Commits, Clean Code, AI-agent guidance) — retained from prior repository practice.
- Root `README.md` placeholder (the full README is produced in phase 12, Doc 12 §2).

### Notes

- Documentation/planning foundation; application implementation began at milestone M2.

---

## Versioning convention

- Pre-1.0: tags `v0.x`, one per completed milestone (Doc 12 §5); API/schema may change between minor versions (SemVer pre-stable).
- Final delivery: `v1.0-demo`.
- The Knowledge Graph schema (`schema_vN`) and prompts (per-file versions) version independently of the software — see [`project/branching-and-releases.md`](project/branching-and-releases.md).

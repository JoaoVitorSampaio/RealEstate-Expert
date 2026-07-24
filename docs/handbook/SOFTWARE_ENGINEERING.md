# Software Engineering Principles — Applied to This Codebase

> This guide does not restate the kit — it says *how each principle is enforced in this specific repository*, with a pointer to the kit section that already mandates it. Reviewers should treat every row as a checklist item.

## SOLID

| Principle | Enforcement in this codebase | Kit reference |
|---|---|---|
| **S** — Single Responsibility | Pipeline stages are separate modules: `app/agents/intent.py`, `app/graph/cypher_generator.py`, `app/graph/validator.py`, `app/graph/ranker.py` — never merged into one "GraphRAG god module." | Doc 06 §1–5 |
| **O** — Open/Closed | New intents are added as a new template in `app/graph/templates.py` + a new entry in the intent taxonomy, without touching `validator.py` or `ranker.py`. New LLM providers are added as a new adapter under `app/llm/`, never by branching inside `AskService`. | Doc 06 §3.1; Doc 02 §1.1 |
| **L** — Liskov Substitution | Any concrete `GraphRepository` (real `MemgraphRepository` or `FakeGraphRepository`) must be interchangeable for every consumer — verified by the shared contract tests of Doc 11 §4. | Doc 11 §4 |
| **I** — Interface Segregation | Four narrow ports (`GraphRepository`, `DocumentRetriever`, `LLMClient`, `EvidenceSource`), not one "repository" god-interface. | Doc 02 §1.1 |
| **D** — Dependency Inversion | LangGraph nodes and services depend on the port Protocols, never on `neo4j`/`gqlalchemy`/`chromadb`/vendor SDKs directly; adapters implement the ports from the outer ring. **Non-negotiable** — this is the rule `test_boundaries.py` enforces. | Doc 02 §1.1; Doc 11 §5 |

## Clean Architecture

Four rings, dependencies point inward only (Doc 02 §1). Concretely:

- `app/graph/repository.py`, `app/rag/`, `app/llm/`, `app/api/` (routers) = outer rings (adapters, frameworks/drivers).
- `app/services/`, `app/agents/` (LangGraph nodes/workflow) = application (use cases).
- `app/repositories/ports.py`, `app/models/` (domain entities) = innermost ring.
- The composition root (`app/api/dependencies.py`) is the **only** place concretions are instantiated and wired to ports (Doc 09 §2). No other module may do this — it is the single seam where the ring boundary is deliberately crossed.

## Clean Code

- Names follow the ubiquitous-language table (Doc 01 §2): code identifiers in English matching the domain terms 1:1 (`Property`, `Neighborhood`, `NEAR`), never ad hoc translations.
- A function/node does one pipeline stage; if a node needs "and" to describe it, split it (mirrors the existing node decomposition in Doc 02 §3.1 — don't collapse nodes for convenience).
- No comments restating code; comments only for non-obvious business rules (e.g., why `NEAR` has a 1500m threshold — cite Doc 03 §3 modeling rule 1 instead of re-explaining it inline).

## DRY

- Cypher lives only in `app/graph/templates.py` (+ `cypher_generator.py` for the fallback path) — never copy-pasted into a node or a test fixture. Tests reference the template, they don't reimplement it.
- Prompts live only as versioned files in `app/prompts/` — a prompt string never appears twice (once as a file, once inline "for convenience").

**Deliberate non-DRY**: the two graph-loading paths (`graph/load.cypher` and `IngestionService.seed_graph()`, Doc 05 §1) are intentionally parallel implementations, not one calling the other — Doc 03 §6 requires both to exist independently (a framework-free reproducibility path and an application path), and Doc 05 §1 requires a test asserting they produce identical graphs. Do not "simplify" this into a single path.

## KISS

- Cypher acquisition is **template-first**, LLM-fallback only when necessary (ADR-003) — the simpler, deterministic path is preferred whenever it covers the question; free-form generation is the escape hatch, not the default.
- The System Prompt (Doc 08 §2) is one call, no tool use, no multi-turn state in v1 — resist adding conversational memory or agent tool-calling before it's actually required.

## YAGNI

- No ML price-prediction implementation — only the `EvidenceSource`/`PriceModelSource` seam (Doc 00 §6.4). Don't scaffold a price service "for later."
- No multi-agent orchestration, no MCP server — explicitly out of scope (see `docs/handbook/AI_ENGINEERING.md` §9).
- No Redis/distributed cache, no client/server Chroma — embedded Chroma is enough for v1 (ADR-006); revisit only if a real scale need appears.

## High cohesion / low coupling

- Each `app/graph/*` module owns one concern (templates, generation, validation, ranking, repository) — high cohesion within the module, low coupling between them (they only exchange typed DTOs: `GraphEvidence`, `Entity`, `Rel`).
- `app/ui/` is coupled to nothing in `app/` except `schemas` — it talks HTTP only (Doc 11 §5). This is enforced, not just conventional.

## Repository Pattern

`GraphRepository` and `DocumentRetriever` ports abstract Memgraph and Chroma respectively (Doc 02 §1.1). Consumers (`AskService`, LangGraph nodes) never see a driver session or a Chroma client — only the port's typed methods.

## Service Layer

`AskService`, `IngestionService`, `SchemaService` (Doc 02 §4) sit between the API/UI and the domain/agent internals. Routers (`app/api/routers/`) call services; services orchestrate ports and the LangGraph workflow; routers never call a port directly.

## Dependency Injection

Constructor injection everywhere + FastAPI `Depends` at the HTTP edge (Doc 02 §1.1, §6). The composition root (`app/api/dependencies.py`) is the only file allowed to instantiate a concrete adapter (Doc 09 §2) — this is checked by the architecture test, not left to convention.

## DDD (where it earns its keep)

Applied tactically, not strategically — one bounded context (real estate recommendation), not several:

- **Entities with identity**: `Property`, `Neighborhood`, `UserProfile` (Doc 01 §3).
- **Ubiquitous language**: the PT↔EN table (Doc 01 §2) is binding — code and graph labels never drift from it.
- **Domain rules as first-class knowledge**: the eight rules of Doc 01 §5 (family fit, student fit, investment fit, financing eligibility, pet rule, commute rule, conflict rule, honesty rule) are the actual "expert" logic — they live in the ranker and the agent contract, not scattered as inline conditionals.
- Full strategic DDD (multiple bounded contexts, context mapping) is **not** applied — one course-project-sized domain does not need it (YAGNI).

## Twelve-Factor

- **Config**: `pydantic-settings` reading `.env` exclusively; `.env.example` committed, `.env` gitignored (Doc 02 §6, Doc 04 §4).
- **Backing services**: Memgraph and Chroma are attached resources, addressed via `MEMGRAPH_URI`/`CHROMA_DIR` — swappable without code change.
- **Logs as event streams**: `structlog` JSON to stdout, aggregated by `docker compose logs -f` — the app never manages log files itself (Doc 02 §6, Doc 04 §6).
- **Processes**: the API is stateless per request; conversational state is explicitly out of scope for v1 (Doc 08 §1).
- **Admin processes**: `make seed` / `make index-docs` are one-off processes run in the same environment as the release, not baked into the app's request path (Doc 04 §5).

## Strong typing & Pydantic v2

Every port method, every LangGraph state field (`ExpertState`, Doc 02 §3), every API schema (Doc 09) is a typed Pydantic v2 model. `mypy` clean is a phase-12 gate (Doc 11 §6) but the discipline applies from phase 2 onward — untyped code is not "fixed later."

## Testability

Every port has an in-memory fake (Doc 11 §4); every LangGraph node is unit-testable with fakes; nothing in `domain`/`application` requires Docker to test. See `TESTING_GUIDE.md` for the full strategy — this document only states the *design* consequence: if a class is hard to test without Memgraph/Chroma/a real LLM, it has a DIP violation, not a "testing gap."

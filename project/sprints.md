# Sprints — 4-developer parallel plan

> Reorganized for a team of **four developers working in parallel**. The rule that governs this plan: **within any single sprint, no developer waits on another developer.** Every cross-person dependency is satisfied by an artifact produced in a **previous** sprint, never the same one. Where a lane would otherwise need something built in the same sprint, it builds against a **port (Protocol) + a fake** — which is exactly what the DIP spine (Doc 02 §1.1) exists for.
>
> This layers ownership on top of the existing backlog (`backlog.md`, `issues.md`); the issue codes (F-/KG-/IN-/DA-/PO-/GR-/RG-/AG-/AP-/UI-/QA-) are unchanged.

## Team & vertical ownership

| Developer | Vertical (owns end-to-end) | CODEOWNERS areas |
|---|---|---|
| **João Vitor** | Foundation · Infra/Docker · Orchestration & Agent glue · CI/Delivery (the integrating spine) | `@owner-infra`, `@owner-agent`, `@owner-architecture` |
| **Allan** | Knowledge Graph: schema · ingestion · graph repository & schema service | `@owner-graph`, `@owner-data`, `@owner-graphrag` (repo) |
| **Luiz Filipe** | GraphRAG & LLM: provider adapters · intent · Cypher generation/validation · ranking | `@owner-graphrag`, `@owner-ai` |
| **Vinicius** | Document RAG · API · UI | `@owner-rag`, `@owner-api`, `@owner-ui` |

Each developer owns their vertical across every sprint, so knowledge compounds and review routing (CODEOWNERS) is stable.

---

## Sprint 1 — Foundation & independent authoring

**Why it's parallel:** four tracks that share **zero code**. Three are non-Python artifacts (Cypher, prompt Markdown, seed data) that don't need the skeleton to exist; the fourth *is* the skeleton.

| Dev | Task | Issues | Depends on (prior sprint) |
|---|---|---|---|
| **João Vitor** | Phase 2 skeleton (tree, `pyproject`, ruff/mypy, pre-commit, `Settings`, logging, Makefile) **+ define the port Protocols** `app/repositories/ports.py` (interface-only, no impl) | F-01…F-08 (#19–#26) | — |
| **Allan** | Phase 3 KG schema — `graph/schema.cypher`, `constraints.cypher`, `indexes.cypher` (pure Cypher from Docs 01/03; creates `graph/`) | #4 | — |
| **Luiz Filipe** | Author the prompt files `app/prompts/{intent,cypher_gen,agent_system,rag_query}.md` (Markdown, verbatim/derived from Docs 06/08) | new S1 issue | — |
| **Vinicius** | Author seed data — `data/csv/*.csv`, `data/documents/*.md`, `data/SOURCES.md` (coverage minimums Doc 01 §6; provenance R5) | new S1 issue (data-authoring part of #6) | — |

**Exit:** skeleton green (`ruff`/`mypy`/`pytest`/`pre-commit`); ports defined; schema idempotent on the pinned image; prompt files present; seed data meets coverage minimums.

---

## Sprint 2 — First code against interfaces

**Why it's parallel:** everyone now has the skeleton **and the ports** from Sprint 1. Each lane writes real code against a Protocol; the graph repo, LLM adapters, and RAG indexer never import each other — they meet only at the ports, tested with fakes.

| Dev | Task | Issues | Depends on (prior sprint) |
|---|---|---|---|
| **João Vitor** | Phase 4 Docker — `docker-compose.yml`, Dockerfiles, real `make up/down/seed` targets | #5 | schema `graph/*.cypher` (Allan S1); skeleton (JV S1) |
| **Allan** | Phase 5 ingestion code — `load.cypher`, `IngestionService.seed_graph()`, row models, integrity tests | #6 | ports (JV S1), schema (his S1), seed CSVs (Vinicius S1) |
| **Luiz Filipe** | Phase 6 LLM adapters — `OpenAI/Gemini/Anthropic/Ollama` behind `LLMClient` + factory + `FakeLLMClient` | #7 (LLM part) | `LLMClient` port (JV S1), prompt files (his S1) |
| **Vinicius** | Phase 8 RAG indexer + retriever against `DocumentRetriever`/`LLMClient` ports (fake embed) | #9 | ports (JV S1), seed docs (his S1) |

**Exit:** `docker compose up` healthy + `make seed` applies cypher; ingestion idempotent; provider switch verified with fakes; RAG indexer chunks + persists with a fake embedder.

---

## Sprint 3 — Retrieval complete + integration starts

**Why it's parallel:** the graph repository and LLM adapters exist (Sprint 2), so the GraphRAG lane and the RAG/API lane advance independently, while the glue lane starts assembling context from evidence types that already exist.

| Dev | Task | Issues | Depends on (prior sprint) |
|---|---|---|---|
| **João Vitor** | Phase 9 start — `ExpertState` + `merge_context` node (KG-first ordering, conflict rule, token budget) | #10 (part) | `GraphEvidence` (Allan S2), `DocEvidence` (Vinicius S2), prompts (Luiz S1) |
| **Allan** | Phase 6 finish — `MemgraphRepository` expansion+paths, `SchemaService`; `make seed` on the running stack; coverage/integrity tests | #7 (graph part) | Docker stack (JV S2), ingestion (his S2) |
| **Luiz Filipe** | Phase 7 — intent detection, per-intent templates, the 5-check validator **+ its exhaustive suite**, ranker, `graph_retriever` node | #8 | `LLMClient` (his S2), `GraphRepository` (Allan S2), schema/templates (Allan S1) |
| **Vinicius** | Phase 8 finish + Phase 10 API scaffold — app factory, `/health`, `/graph/schema`, composition root — against a `FakeAskService` | #9, #11 (scaffold) | ports (JV S1), RAG (his S2) |

**Exit:** every validator case green; 7 demo questions resolve via template + meet minimums; `merge_context` tests green; API health/schema endpoints up.

---

## Sprint 4 — End-to-end answers + API

**Why it's parallel:** the retrievers (graph + doc) are done, so the glue lane completes the agent while the API lane builds routers against a fake service and the KG/GraphRAG lanes harden with tests — no lane blocks another.

| Dev | Task | Issues | Depends on (prior sprint) |
|---|---|---|---|
| **João Vitor** | Phase 9 finish — generation, `answer_parser`, `answer_validator` (downgrade-only rubric + exhaustive suite), `workflow.py` wiring, `AskService` | #10 | `graph_retriever` (Luiz S3), doc retriever (Vinicius S3), `merge_context` (his S3) |
| **Allan** | Golden/integration data, `test_coverage_map`, `test_seed_integrity`, conflict-flow (KG-authoritative) support, graph-marked tests | #6/#8 tests | seeded stack (his S2/S3) |
| **Luiz Filipe** | GraphRAG hardening — LLM-fallback generator, adversarial validator cases, GraphRAG integration tests | #8 | validator/ranker (his S3) |
| **Vinicius** | Phase 10 finish — `/ask` + `/ingest` routers, 6 error mappings, middleware, rate limit; swap `FakeAskService` → real when it lands | #11 | API scaffold (his S3); real `AskService` (JV S4, via fake until swap) |

**Exit:** golden + not-found + conflict + adversarial tests green (M9); example payloads + all 6 error mappings work (M10).

---

## Sprint 5 — UI, quality & delivery

**Why it's parallel:** functional core is done; the four lanes finish orthogonal things (architecture tests/CI, graph test depth, agent test completion, UI+docs).

| Dev | Task | Issues | Depends on (prior sprint) |
|---|---|---|---|
| **João Vitor** | Phase 12 — `test_boundaries` (architecture), CI workflow, coverage gate, `v1.0-demo` tag | #13 | full app (all S1–S4) |
| **Allan** | Phase 12 — graph/integration suites to ≥ 80%, `make test-graph` green, demo dataset polish | #13 | seeded stack, tests (his S4) |
| **Luiz Filipe** | Agent/GraphRAG golden + adversarial completion; help harden the anti-hallucination gate | #8/#10 | agent (JV S4) |
| **Vinicius** | Phase 11 Streamlit UI + full README + `docs/demo-roteiro.md` | #12, #13 (docs) | API (his S4) |

**Exit:** `make test`/`test-graph` green; CI self-consistent; README renders; fresh-machine bootstrap (clone→`make demo`→7 questions) documented; all 12 phases re-verified (M12); tag `v1.0-demo`.

---

## How the "nobody waits" guarantee holds

1. **Ports before implementations.** `app/repositories/ports.py` is defined in Sprint 1 (interface-only), so from Sprint 2 on, any lane can build and test against a Protocol + fake without the concrete implementation existing yet (Doc 02 §1.1, Doc 11 §4).
2. **Non-code artifacts first.** Schema (Cypher), prompts (Markdown), and seed data (CSV/MD) have no code dependency, so three lanes are productive on day one while the skeleton is built.
3. **Two apparent same-sprint boundaries are fake-bridged.** RAG-needs-embed (S2) and API-needs-AskService (S4) are both resolved with a fake at the port and a trivial swap when the real thing lands — the lane is never idle.
4. **Vertical ownership.** Each dev's internal task order (e.g. Allan: schema → ingestion → repository) is *self*-sequencing, which is fine — it's their own lane, not a cross-person wait.

## Cadence & ceremonies

- One sprint ≈ one week. Each starts by moving that sprint's issues to *in progress* (filter by `sprint:sN` + `owner:*` labels) and ends with the phase handoff report(s) from `prompts/_global.json`.
- Risks re-reviewed at each boundary (`docs/requirements/08-risk-analysis.md`); a materialized risk is logged and, if it reveals a kit gap, raised as a proposed ADR.
- Cross-lane integration points (merge_context ← evidence; API ← AskService) are reviewed jointly by the two owning developers (CODEOWNERS requests both).
- If the timeline slips, the safe compressions are UI (P2) and docs (Vinicius/Allan S5) — the P1 functional core is complete by end of Sprint 4.

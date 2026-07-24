# Milestones

> M1–M12 mirror the 12 implementation phases (`prompts/phase01.json`–`phase12.json`) 1:1. These are also created as GitHub milestones on the repository. Each milestone's completion criteria are that phase's acceptance criteria — restated here so the plan is readable without opening each JSON.

| Milestone | Phase | Objective | Completion criteria (= phase acceptance) |
|---|---|---|---|
| **M1 — Project understanding** | 01 | Read/internalize docs 00–02, no code | Accurate restatement produced; ambiguity list produced (may be empty) |
| **M2 — Repository skeleton & tooling** | 02 | Directory tree, Poetry, ruff/mypy, pre-commit, Settings, logging | `ruff`/`mypy`/`pytest` pass; `pre-commit run --all-files` passes; tree matches Doc 00 §7 |
| **M3 — Knowledge Graph schema** | 03 | `schema.cypher`, `constraints.cypher`, `indexes.cypher` | Files idempotent (run twice cleanly) on the pinned Memgraph; schema.cypher matches Doc 03 §2–3 exactly |
| **M4 — Docker infrastructure** | 04 | compose, Dockerfiles, Makefile | `compose config` validates; memgraph healthy; `make seed` applies phase-3 cypher; images build clean |
| **M5 — Datasets, load & ingestion** | 05 | seed CSVs, SOURCES.md, load.cypher, `seed_graph()` | `make seed` idempotent; coverage-map test passes; SOURCES.md complete |
| **M6 — Ports, repository, schema svc, LLM adapters** | 06 | Protocols + MemgraphRepository + SchemaService + 4 LLM adapters | Contract tests green; provider switch verified; `GraphEvidence.paths` populated when `row_count > 0` |
| **M7 — GraphRAG pipeline** | 07 | intent, template/LLM Cypher, validation, ranking | All validator cases pass; 7 demo questions resolve via template + meet minimums; single-regeneration policy holds |
| **M8 — Document RAG** | 08 | Chroma indexer + intent-aware retriever | `make index-docs` idempotent; financing retrieves ≥1 relevant chunk; manifest-mismatch test passes |
| **M9 — Expert agent & workflow** | 09 | merge, generation, answer parse/validate, AskService, ExpertFlow | 7 golden tests green; adversarial tests pass; confidence-downgrade path covered |
| **M10 — FastAPI** | 10 | routers, schemas, composition root, error mapping | Example payloads work end-to-end; health reflects dependency state; all 6 error mappings tested |
| **M11 — Streamlit UI** | 11 | single-page demo UI | All 4 acceptance items of Doc 10 §4 verified against the running stack |
| **M12 — Tests, CI, README, delivery** | 12 | architecture tests, CI, coverage, README, demo script, ADRs | `make test`/`test-graph` green; CI self-consistent; README renders; all 12 phases re-verified |

## Sequencing rule

Milestones are **strictly ordered** — M(n) cannot start before M(n-1)'s completion criteria are met, because each phase's context and outputs are inputs to the next (`prompts/_global.json`: phases executed in order). The two exceptions where limited parallelism is safe are documented in [`sprints.md`](sprints.md) (e.g., M8 Document RAG shares only the seed data of M5 and can overlap M7's tail). The dependency graph is made explicit in [`backlog.md`](backlog.md).

## Relationship to the 8-week roadmap

Doc 00 §8 gives an 8-week calendar; the 12 phases/milestones map onto those 8 weeks in [`sprints.md`](sprints.md) (some weeks absorb two phases). The milestone list is the *what*; the sprint plan is the *when*.

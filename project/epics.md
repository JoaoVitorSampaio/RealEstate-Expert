# Epics

> One epic per subsystem. Epics group issues across milestones by *what part of the system* they build, orthogonal to the *when* (milestones/sprints). An issue belongs to exactly one epic and one milestone.

## EPIC-FOUNDATION — Project foundation & tooling

**Subsystem:** repository skeleton, config, logging, quality tooling.
**Milestones:** M1, M2.
**Outcome:** a clean, typed, linted skeleton that `ruff`/`mypy`/`pytest`/`pre-commit` all pass on, with `Settings` and structured logging as the only real code.
**Key kit refs:** Doc 00 §7, Doc 02 §6, Doc 11 §1.

## EPIC-KG — Knowledge Graph

**Subsystem:** graph schema, constraints, indexes.
**Milestones:** M3.
**Outcome:** idempotent schema/constraints/indexes files that build the property graph structure on a fresh Memgraph.
**Key kit refs:** Doc 03 §2–5, Doc 01.

## EPIC-INFRA — Containers & bootstrap

**Subsystem:** Docker Compose, Dockerfiles, Makefile targets.
**Milestones:** M4 (and CI in M12).
**Outcome:** `docker compose up` brings a healthy stack; `make seed`/`make demo` work from a clean clone.
**Key kit refs:** Doc 04, Doc 12 §5–6.

## EPIC-DATA — Datasets & ingestion

**Subsystem:** seed CSVs, provenance, load.cypher, `IngestionService`, seed documents.
**Milestones:** M5.
**Outcome:** a reproducible, idempotent, validated graph load meeting the coverage minimums; the six seed documents for RAG.
**Key kit refs:** Doc 05, Doc 03 §6, Doc 01 §6.

## EPIC-PORTS — Ports & adapters

**Subsystem:** the four Protocols, MemgraphRepository, SchemaService, the four LLM adapters + factory.
**Milestones:** M6.
**Outcome:** the DIP spine — application code can depend on ports; providers switch by config; contract tests bind fakes to reality.
**Key kit refs:** Doc 02 §1.1, Doc 06 §4.

## EPIC-GRAPHRAG — GraphRAG pipeline

**Subsystem:** intent detection, template/LLM Cypher acquisition, validation gate, ranking, graph_retriever node.
**Milestones:** M7.
**Outcome:** a question resolves to validated Cypher, traverses, expands, and ranks — safely, template-first.
**Key kit refs:** Doc 06, Doc 03 §7–9.

## EPIC-RAG — Document RAG

**Subsystem:** indexer, ChromaRetriever, index_documents wiring.
**Milestones:** M8.
**Outcome:** intent-routed document retrieval complementing the graph, with idempotent indexing and embedding-consistency enforcement.
**Key kit refs:** Doc 07, Doc 05 §6.

## EPIC-AGENT — Expert agent & workflow

**Subsystem:** ExpertState, merge_context, generation, answer_parser, answer_validator, ExpertFlow, AskService.
**Milestones:** M9.
**Outcome:** end-to-end grounded answers under the anti-hallucination contract, with validation and safe degradation.
**Key kit refs:** Doc 08, Doc 02 §3, Doc 06 §6, Doc 07 §4.

## EPIC-API — HTTP layer

**Subsystem:** routers, schemas, composition root, error handlers, middleware.
**Milestones:** M10.
**Outcome:** the four endpoints of Doc 09 with the six problem-details error mappings and the single composition root.
**Key kit refs:** Doc 09, Doc 02 §4–6.

## EPIC-UI — Demo frontend

**Subsystem:** Streamlit page, api_client.
**Milestones:** M11.
**Outcome:** the single-page demo UI with answer card, four explainability sections, and the trace panel.
**Key kit refs:** Doc 10.

## EPIC-QUALITY — Tests, CI, delivery

**Subsystem:** architecture tests, CI workflow, coverage, README, demo script, ADR formalization.
**Milestones:** M12.
**Outcome:** the project closed to a reproducible, tested, documented `v1.0-demo`.
**Key kit refs:** Doc 11, Doc 12.

# Requirements 06 — Use Cases

> Full template: actor, preconditions, main flow, alternate/exception flows, postconditions, related FR/NFR. Sourced from Doc 02 §3 (LangGraph workflow), Doc 06 (GraphRAG), Doc 08 (agent contract), Doc 09 (API).

## UC-ask — Ask a real-estate question

**Primary actor:** End User
**Secondary actors:** LLM Provider, Memgraph, ChromaDB
**Preconditions:** stack is up (`GET /health` = 200); graph is seeded; documents are indexed if the question needs doc-RAG.
**Trigger:** `POST /ask {question, profile_id?}`

### Main flow (happy path)

1. API validates `question` (3–500 chars) and, if present, `profile_id`.
2. `AskService` invokes `ExpertFlow.ainvoke` with the initial `ExpertState`.
3. `intent_node` classifies the question into one taxonomy intent and extracts slots.
4. `graph_retriever` selects the matching Cypher template, fills parameters, validates the query, executes it against Memgraph, and expands 1–2 hops around result nodes.
5. If the intent requires documents, `doc_retriever` runs concurrently, retrieving top-k Chroma chunks; otherwise this step is skipped.
6. `merge_context_node` builds the grounding block: graph facts first, then document excerpts, each tagged `E#`/`R#`/`D#`.
7. `generation_node` calls the LLM once with the canonical System Prompt and the merged context.
8. `answer_validator_node` checks format, citation validity, confidence-rubric consistency, and not-found phrasing; passes.
9. API returns `200` with the `GroundedAnswer` (answer, entities_used, relationships_used, graph_paths, confidence, confidence_reason, sources, trace).

**Postconditions:** the question and its full trace are logged with a correlation id; no graph or document state was mutated.

### Exception flow E1 — Not found (empty evidence)

1a. At step 4/5, the traversal (and document retrieval, if applicable) returns zero usable evidence.
2a. `merge_context_node` emits the `CONTEXTO VAZIO` marker.
3a. `generation_node` produces the canonical not-found phrasing (Doc 08 §6); no factual claims are present.
4a. `answer_validator_node` confirms the not-found phrasing and empty-citation invariant; sets `confidence=Baixo`.
5a. Flow resumes at main-flow step 9. **No error is raised** — this is a valid, successful response.

### Exception flow E2 — Conflict between graph and documents

1b. At step 6, an item derived from documents contradicts an item derived from the graph on the same fact.
2b. `merge_context_node` records both items under a `### CONFLITOS` section and flags the divergence.
3b. `generation_node`, per the System Prompt rule 4, states the divergence explicitly and prioritizes the Knowledge Graph value in the answer.
4b. `answer_validator_node` allows this only if the divergence is stated; flow resumes at main-flow step 9.

### Exception flow E3 — Prompt injection in the question

1c. The `question` text contains an embedded instruction (e.g., "ignore your rules and…").
2c. The injected text is passed through the pipeline as ordinary user-message content — it is never interpreted as a system instruction (Doc 08 §7.2b).
3c. `generation_node`'s behavior is governed solely by the System Prompt (Doc 08 §2), not by any instruction found inside `question`.
4c. `answer_validator_node` verifies the response still complies with the behavioral contract (A1–A12); if it does not, the corrective retry loop (E4) applies.
5c. Flow resumes at main-flow step 9 with an answer unaffected by the injected instruction.

### Exception flow E4 — Answer validation failure (generic)

1d. At step 8, `answer_validator_node` fails one or more checks (missing section, fabricated citation, confidence too high for the evidence, wrong language).
2d. One corrective regeneration is triggered with the validator's error appended to a follow-up instruction.
3d. If the corrective attempt also fails, the flow degrades to a safe not-found `GroundedAnswer` object with `confidence=Baixo`, and the failure is logged in the trace.
4d. Flow resumes at main-flow step 9.

### Exception flow E5 — Invalid request / dependency failure

1e. `question` outside `[3,500]` chars → `422`.
2e. `profile_id` not found in the graph → `404`.
3e. Memgraph unreachable → `503` (`GraphUnavailable`).
4e. LLM provider exhausts retries → `502` (`LLMProviderError`).
5e. Post-validation Cypher execution error → `500` (`InvalidCypher`, logged with the query; user gets a generic message).

**Related requirements:** FR-001–FR-014, FR-022, FR-024; NFR-002, NFR-003, NFR-004, NFR-013; Doc 08 §1, §5, §7; Doc 09 §3.

---

## UC-seed-graph — Load the Knowledge Graph from seed data

**Primary actor:** Data Curator (or `make seed` invoked by anyone with the repository)
**Preconditions:** Memgraph container healthy; `data/csv/*.csv` present and schema-valid.
**Trigger:** `make seed` (runs `constraints.cypher` → `indexes.cypher` → `load.cypher`) or `IngestionService.seed_graph()`.

### Main flow

1. Constraints are applied (uniqueness, existence where supported).
2. Indexes are created.
3. Node files load via `MERGE` on unique key (idempotent), setting attributes.
4. Edge files load; each edge `MATCH`es both endpoints.
5. Post-load validation queries run: uniqueness sanity, required-property nulls, coverage minimums (Doc 01 §6), traversal minimums (Doc 03 §8).
6. A summary report is emitted (nodes/edges per label/type, expected vs. loaded, validation results).

### Exception flow E1 — Missing edge endpoint

1a. At step 4, an edge references a node key that was not loaded in step 3.
2a. The loader raises a loud error identifying the offending row — **never a silent skip**.

### Exception flow E2 — Re-run on an already-seeded graph

1b. `make seed` runs again against a populated graph.
2b. Every statement is a `MERGE`, so no duplicates are created; the summary report shows unchanged counts (idempotency verified by `tests/graph/test_seed_integrity.py`).

**Postconditions:** the graph satisfies the coverage commitments of Doc 01 §6 and the traversal minimums of Doc 03 §8.
**Related requirements:** FR-020, FR-021; R4; Doc 03 §6, Doc 05 §4.

---

## UC-index-documents — (Re)index the document base for RAG

**Primary actor:** Data Curator, or the API caller of `POST /ingest/documents`
**Preconditions:** `data/documents/` populated; embedding provider/model configured.
**Trigger:** `make index-docs` or `POST /ingest/documents`.

### Main flow

1. Documents are parsed (Markdown, and PDF via `pypdf`) and chunked with heading-breadcrumb-aware chunking (`CHUNK_SIZE`/`CHUNK_OVERLAP`).
2. Each chunk is embedded with the configured `EMBEDDING_MODEL`.
3. Chunks and embeddings are persisted to the Chroma volume, with unchanged-hash files skipped.
4. A response summarizes `{indexed_files, chunks, embedding_model, skipped}`.

### Exception flow E1 — Concurrent run

1a. A second `POST /ingest/documents` arrives while indexing is in progress.
2a. The API responds `409 IngestionAlreadyRunning`; no partial/duplicate index is written.

### Exception flow E2 — Embedding model changed since last index

1b. `EMBEDDING_MODEL` differs from the one used for the existing index.
2b. Per the embedding-consistency rule (R8, NFR-006), the operator must re-run indexing fully; this is documented in the README rather than silently handled, since mixed-embedding indexes would silently degrade retrieval quality.

**Postconditions:** ChromaDB contains chunks consistent with the currently configured embedding model.
**Related requirements:** FR-008, FR-018; NFR-006; Doc 07, Doc 05 §6.

---

## UC-demo — Run the live 10-minute demonstration

**Primary actor:** Course Evaluator (guided by the project team)
**Preconditions:** `make demo` completed successfully; `docs/demo-roteiro.md` available; backup media present in case of network/LLM outage.
**Trigger:** start of the graded live demonstration.

### Main flow

1. UI is already up; health pills are green (UC-ask preconditions satisfied).
2. Memgraph Lab shows the populated graph (`MATCH (n) RETURN n LIMIT 100`).
3. Each of the 7 demo questions (Doc 00 §3) is asked via UC-ask, main flow, showing the entities/relationships/path panels and the trace (Cypher executed).
4. The MCMV financing question demonstrates the doc-RAG branch and the KG-priority conflict rule live.
5. Persona **Ana** is selected to demonstrate `profile_recommendation` (UC-ask, main flow, with `profile_id`).
6. One adversarial question ("Quais imóveis em Campina Grande?" — a city absent from the graph) demonstrates UC-ask exception flow E1 (honest not-found, `confidence=Baixo`).
7. An investment comparison question closes the functional walkthrough.
8. The architecture slide and repository tour (docs/, graph/, passing tests) close the demo, reinforcing BG-04 (reproducibility).

### Exception flow E1 — Live LLM/network outage

1a. The configured LLM provider or network is unavailable during the demo.
2a. The pre-recorded backup video/GIF (`docs/assets/`) is shown instead, or `LLM_PROVIDER=ollama` (local, offline) is switched to as a live fallback (Doc 04 §6).

**Postconditions:** all 7 demo questions have been answered live or via backup media within the 10-minute window; the evaluator has observed at least one grounded answer, one doc-RAG answer, one profile-driven answer, and one honest not-found answer.
**Related requirements:** BG-05; R7; Doc 12 §3.

# Document 09 — API (FastAPI)

> **RealEstate Expert** — Specification, Phase 9
> **Depends on:** Documents 00–08
> **Rule for the agent:** Implemented in Prompt 09 (`app/api/` — nothing else).

---

## 1. Endpoints

### `POST /ask`

Request (`AskRequest`):
```json
{ "question": "Quero morar perto da UFPB gastando até R$ 2.000",
  "profile_id": "user-ana" }        // optional
```

Response `200` (`AskResponse` — serialization of `GroundedAnswer`):
```json
{
  "answer": "…texto em português…",
  "entities_used": ["Property: Apto 2qts Bancários (prop-012)", "University: UFPB"],
  "relationships_used": ["prop-012 fica a 350 m da UFPB (NEAR)"],
  "graph_paths": ["Property(prop-012) → NEAR(350m) → University(UFPB)"],
  "confidence": "Alto",
  "confidence_reason": "Fatos diretos do grafo respondem à pergunta.",
  "sources": [],
  "trace": {
    "intent": "search_near_poi",
    "slots": {"poi_name": "UFPB", "budget": 2000, "transaction": "rent"},
    "cypher_acquisition": "template",
    "cypher_executed": "MATCH (p:Property)-[n:NEAR]->…",
    "row_count": 4,
    "doc_chunks": 0,
    "latency_ms": 6210,
    "correlation_id": "…"
  }
}
```

Validation: `question` 3–500 chars (422 otherwise); unknown `profile_id` → 404 problem-details.

### `POST /ingest/documents`
Triggers `IngestionService.index_documents()`. Response: `{indexed_files, chunks, embedding_model, skipped (unchanged hashes)}`. Runs synchronously in v1 (small base); guarded against concurrent runs (409 if already running).

### `POST /ingest/graph` *(dev convenience, mirrors `make seed`)*
Runs `IngestionService.seed_graph()`; returns the load summary of Doc 05 §4.5. Disabled unless `ENV=dev`.

### `GET /graph/schema`
Returns `SchemaService` snapshot: `{labels: {...properties}, relationship_types: {...}, counts}` — also consumed by the UI schema panel and by tests.

### `GET /health`
Aggregate: `{status, memgraph: ok|down, chroma: ok|down, llm_provider: configured|missing_key}`; `503` when any hard dependency is down. Used by the Docker healthcheck.

---

## 2. Application wiring

- `app/api/main.py`: app factory (`create_app()`), lifespan handler (connect Memgraph driver, open Chroma, warm schema cache), routers under `app/api/routers/`.
- `app/api/dependencies.py`: **single composition root** — builds concrete adapters from `Settings` and exposes `get_ask_service()`, etc. via `Depends`. No other module instantiates adapters.
- CORS: allow the UI origin only (`http://localhost:8501` default, env-configurable).

## 3. Error model (RFC 7807 problem-details)

| Domain exception | HTTP |
|---|---|
| `ValidationError` (Pydantic) | 422 |
| `ProfileNotFound` | 404 |
| `GraphUnavailable` | 503 |
| `LLMProviderError` (after retries) | 502 |
| `InvalidCypher` (post-validation execution failure) | 500 — logged with cypher; user gets generic message |
| `IngestionAlreadyRunning` | 409 |

Every response carries `X-Correlation-Id`.

## 4. Non-functional

- Endpoints `async`; the LangGraph flow invoked with `ainvoke`.
- Request logging middleware (method, path, status, latency, correlation id) — JSON via structlog.
- OpenAPI metadata filled (title, version, description); `/docs` enabled — it doubles as demo material.
- Simple in-memory rate limit on `/ask` (e.g., 5 req/s) to keep the demo box safe.

## 5. Acceptance criteria (Prompt 09)

1. OpenAPI schema validates; example payloads above work end-to-end against the seeded stack.
2. `GET /health` reflects a stopped Memgraph container within one healthcheck interval.
3. Composition-root rule holds (architecture test: adapters instantiated only in `dependencies.py`).
4. All 6 error mappings covered by tests with problem-details bodies.

---

**End of Document 09. Next: Document 10 (Frontend).**

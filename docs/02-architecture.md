# Document 02 — Architecture

> **RealEstate Expert** — Specification, Phase 2
> **Depends on:** Documents 00, 01
> **Rule for the agent:** This document defines how everything connects. **No code in this phase.**

---

## 1. Architectural Style

**Clean Architecture** with four rings. Dependencies point inward only.

```
┌─────────────────────────────────────────────────────────┐
│  Frameworks & Drivers                                   │
│  Streamlit · FastAPI · Memgraph driver · Chroma ·       │
│  OpenAI/Gemini/Anthropic/Ollama SDKs · Docker           │
│  ┌───────────────────────────────────────────────────┐  │
│  │  Interface Adapters                               │  │
│  │  API routers/schemas · GraphRepository (concrete) │  │
│  │  ChromaRetriever · LLM provider adapters ·        │  │
│  │  CSV loaders                                      │  │
│  │  ┌─────────────────────────────────────────────┐  │  │
│  │  │  Application (Use Cases)                    │  │  │
│  │  │  AskService · IngestionService ·            │  │  │
│  │  │  LangGraph workflow (nodes = use-case steps)│  │  │
│  │  │  ┌───────────────────────────────────────┐  │  │  │
│  │  │  │  Domain                               │  │  │  │
│  │  │  │  Entities (Property, Neighborhood…)   │  │  │  │
│  │  │  │  Domain rules · Ports (interfaces)    │  │  │  │
│  │  │  └───────────────────────────────────────┘  │  │  │
│  │  └─────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 1.1 Ports (interfaces defined in the domain/application layers)

| Port (Protocol/ABC) | Responsibility | Concrete adapter (outer ring) |
|---|---|---|
| `GraphRepository` | run validated Cypher, fetch subgraphs, schema introspection | `MemgraphRepository` |
| `DocumentRetriever` | top-k semantic retrieval with metadata | `ChromaRetriever` |
| `LLMClient` | `complete(prompt, …) -> str`, `embed(texts) -> vectors` | `OpenAIClient`, `GeminiClient`, `AnthropicClient`, `OllamaClient` |
| `EvidenceSource` | `retrieve(question, intent) -> Evidence` | `GraphRAGSource`, `DocumentRAGSource`, *(future)* `PriceModelSource` |

**DIP is non-negotiable**: LangGraph nodes and services receive ports via constructor injection; no application-layer file may import `neo4j`, `chromadb` or a vendor SDK.

---

## 2. Component View

```
┌──────────────┐   HTTP    ┌──────────────────────────────────────────┐
│ Streamlit UI │──────────►│ FastAPI                                  │
│ (chat page)  │◄──────────│  POST /ask  · POST /ingest/documents     │
└──────────────┘   JSON    │  GET /health · GET /graph/schema         │
                           └──────────────┬───────────────────────────┘
                                          │ AskService (service layer)
                                          ▼
                           ┌──────────────────────────────────────────┐
                           │ LangGraph Workflow (ExpertFlow)          │
                           │                                          │
                           │  intent_node                             │
                           │      │                                   │
                           │  ┌───┴────────────┐                      │
                           │  ▼                ▼                      │
                           │ graph_retriever  doc_retriever           │
                           │  │(GraphRAG)      │(RAG)                 │
                           │  ▼                ▼                      │
                           │   merge_context_node                     │
                           │        │                                 │
                           │   generation_node (LLM)                  │
                           │        │                                 │
                           │   answer_validator_node                  │
                           └────────┬─────────────────────────────────┘
                                    ▼
                     GroundedAnswer {text, entities, relationships,
                                     graph_paths, sources, confidence}

  graph_retriever ──Bolt──► Memgraph (Docker volume)
  doc_retriever  ──────────► ChromaDB (persisted volume)
  generation_node ─────────► LLM provider (via LLMClient port)
```

---

## 3. LangGraph Workflow Specification

State object (`ExpertState`, a Pydantic model) carried across nodes:

```
question: str
intent: Intent            # enum + extracted slots (budget, neighborhood, profile…)
graph_evidence: GraphEvidence | None    # nodes, relationships, paths, cypher_executed
doc_evidence: DocEvidence | None        # chunks, metadata, scores
merged_context: str | None              # grounded context block
answer: GroundedAnswer | None
errors: list[str]
```

### 3.1 Nodes

| Node | Responsibility | Key rules |
|---|---|---|
| `intent_node` | classify question into intent taxonomy (Doc 06 §2) and extract slots | LLM-based with constrained JSON output; falls back to `general_search` |
| `graph_retriever` | select traversal template by intent → generate/fill Cypher → **validate** (read-only, whitelist of labels/rel types, LIMIT enforced) → execute → expand 1–2 hops | never executes unvalidated Cypher; on empty result, records "not found" evidence |
| `doc_retriever` | top-k chunks from Chroma filtered by intent-relevant document types | only runs for intents that need documents (financing, legal, condominium rules); otherwise skipped via conditional edge |
| `merge_context_node` | build the grounding block: graph facts first (authoritative), then document excerpts, each item tagged with provenance | applies conflict rule: KG > documents, divergence flagged |
| `generation_node` | single LLM call with the agent System Prompt (Doc 08) + merged context | temperature low (≤ 0.2); no tools; no external knowledge |
| `answer_validator_node` | check the draft: cites ≥ 1 entity and ≥ 1 relationship when evidence exists; confidence present; every cited entity exists in evidence; "not found" phrasing when evidence empty | on failure: one retry with corrective instruction, then degrade to safe "not found" answer |

### 3.2 Edges

- `intent_node → graph_retriever` (always)
- `intent_node → doc_retriever` (conditional on intent)
- both → `merge_context_node → generation_node → answer_validator_node → END`
- `answer_validator_node → generation_node` (max 1 corrective loop)

**Retrieval and generation are separate nodes with separate modules** — a hard requirement.

---

## 4. Service Layer

| Service | Use case |
|---|---|
| `AskService` | orchestrates one question through `ExpertFlow`; returns `GroundedAnswer`; logs full trace (question, intent, cypher, node/edge counts, docs, latency, tokens) |
| `IngestionService` | (a) graph seeding from CSVs via `graph/load.cypher`; (b) document pipeline: PDF → chunk → embed → Chroma |
| `SchemaService` | exposes the graph schema for `GET /graph/schema` and for Cypher validation |

Services depend on ports; FastAPI wires concretions in a single composition root (`app/api/dependencies.py`).

---

## 5. API Surface (detail in Doc 09)

| Endpoint | Purpose |
|---|---|
| `POST /ask` | `{question, profile_id?}` → `GroundedAnswer` |
| `POST /ingest/documents` | (re)index the document base |
| `GET /graph/schema` | labels, relationship types, property keys |
| `GET /health` | liveness of API, Memgraph, Chroma |

---

## 6. Configuration & Cross-cutting

- **Config**: `pydantic-settings` reading `.env` — `LLM_PROVIDER`, `LLM_MODEL`, `EMBEDDING_MODEL`, `MEMGRAPH_URI`, `CHROMA_DIR`, `LOG_LEVEL`, `TOP_K_DOCS`, `MAX_GRAPH_HOPS`, `CYPHER_ROW_LIMIT`. `.env.example` committed; secrets never committed.
- **Embedding consistency rule (R8)**: the embedding model is set once in config and reused by indexing *and* querying; changing it requires reindexing (documented in README).
- **Logging**: `structlog` JSON logs; one correlation id per question.
- **Errors**: domain exceptions (`GraphUnavailable`, `InvalidCypher`, `LLMProviderError`) mapped to HTTP problem-details at the API edge.
- **Testing seams** (Doc 11): every port has an in-memory fake; LangGraph nodes unit-testable with fakes; golden-answer integration tests over the seeded graph.

---

## 7. Deployment View (detail in Docs 04, 12)

`docker-compose.yml` services:

| Service | Image | Volumes |
|---|---|---|
| `memgraph` | `memgraph/memgraph` (+ Lab optional) | graph data volume; healthcheck on Bolt |
| `api` | project Dockerfile (Python 3.12 slim, Poetry) | mounts `data/` read-only |
| `ui` | Streamlit container | — |
| `chroma` | embedded/persisted in `api` volume (no separate server in v1) | `chroma/` volume |

One-command bootstrap: `docker compose up -d && make seed && make index-docs`.

---

## 8. Architecture Decision Records (to keep in `docs/adr/`)

- ADR-001: Trilha B / property graph over RDF-OWL (rationale in Doc 00 §2).
- ADR-002: Amenities as nodes, not booleans (Doc 01 §3.9).
- ADR-003: Template-first Cypher generation with LLM fallback + validation (Doc 06).
- ADR-004: KG authoritative over documents on conflict (Doc 01 §5.7).
- ADR-005: `EvidenceSource` abstraction as the seam for the future ML price service (Doc 00 §6.4).

---

**End of Document 02. No code yet. Proceed to Document 03 (Knowledge Graph).**

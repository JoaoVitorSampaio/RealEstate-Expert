# C4 — Level 2: Container

> The runtime containers of the system and the volumes/data they use, consistent with Doc 04 (Docker infrastructure) and Doc 13 diagram 06 (deployment). "Container" here is the C4 sense (a separately deployable/runnable process or datastore), which happens to align with Docker containers in this project.

```mermaid
C4Container
    title Container — RealEstate Expert System

    Person(user, "End User")

    System_Boundary(res, "RealEstate Expert System (docker compose)") {
        Container(ui, "UI", "Streamlit :8501", "Single-page chat + explainability/trace panels; talks HTTP only")
        Container(api, "API + Orchestration", "FastAPI + LangGraph :8000 (Python 3.12)", "Endpoints, service layer, ExpertFlow, ports & adapters; embeds ChromaDB")
        ContainerDb(chroma, "ChromaDB", "Embedded PersistentClient", "Document embeddings; lives inside the API process, backed by chroma_data volume")
        ContainerDb(memgraph, "Memgraph", "Memgraph (pinned image) :7687 Bolt", "The Knowledge Graph — property graph, source of truth; backed by memgraph_data volume")
        Container(lab, "Memgraph Lab", ":3000 (profile: dev)", "Visual graph inspection for development and the live demo")
    }

    System_Ext(llm, "LLM Provider", "OpenAI | Gemini | Anthropic | Ollama")

    Rel(user, ui, "Uses", "HTTPS :8501")
    Rel(ui, api, "Calls", "HTTP JSON, API_BASE_URL")
    Rel(api, memgraph, "Executes validated read Cypher; seeds via admin path", "Bolt, depends_on service_healthy")
    Rel(api, chroma, "Indexes & retrieves document chunks", "in-process")
    Rel(api, llm, "Intent, Cypher fallback, generation, embeddings", "HTTPS + key (.env)")
    Rel(lab, memgraph, "Inspects", "Bolt (dev only)")
```

## Container responsibilities

| Container | Responsibility | Key constraint |
|---|---|---|
| **UI** (Streamlit) | Chat interface, answer card, four explainability sections, trace panel, health pills, 7 example buttons, persona selectbox (Doc 10) | Imports nothing from `app/` except `app/schemas`; talks HTTP only (Doc 11 §5) |
| **API + Orchestration** (FastAPI + LangGraph) | HTTP endpoints (Doc 09), service layer (Doc 02 §4), the `ExpertFlow` pipeline (Doc 02 §3), ports & adapters (Doc 02 §1.1), composition root (Doc 09 §2) | The only container holding application logic; adapters instantiated only in `dependencies.py` |
| **ChromaDB** (embedded) | Persisted document-embedding store for the RAG branch (Doc 04 §2.5, Doc 07) | Embedded, not a separate service in v1 (ADR-006); swappable to client/server later via the `DocumentRetriever` port |
| **Memgraph** | The property graph — source of truth (Doc 03) | Pinned image tag (Doc 04 §2.1); read-only from the request path, writes only via the admin ingestion path |
| **Memgraph Lab** | Visual graph inspection | `dev` compose profile only; not part of the served system, present for development and the demo's "show the graph" moment |

## Boundaries this diagram makes explicit

- **The API container is the architectural center of gravity** — it holds all four Clean Architecture rings (Doc 02 §1); the other containers are the UI (outermost, framework) and two backing datastores. This is why the import-boundary architecture test (Doc 11 §5) targets code *inside* this one container.
- **ChromaDB living inside the API process** is a deliberate simplification (ADR-006) — the diagram shows it as a nested datastore, not a peer container, to reflect that it shares the API's lifecycle and volume, not a network hop.
- **Startup ordering** (`api depends_on memgraph: service_healthy`) is a container-level relationship shown via the Bolt edge annotation — enforced by healthcheck, never by `sleep` (NFR-015, Doc 04 §6).

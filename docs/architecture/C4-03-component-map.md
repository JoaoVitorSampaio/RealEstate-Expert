# C4 — Level 3: Component Map

> Components inside the **API + Orchestration** container. Per the bootstrap manifest, this level **maps** C4 components onto the existing kit diagram (`docs/13-diagrams.md` diagram 01, "componentes") rather than redrawing it — the authoritative picture is diagram 01; this document is the table that ties each C4 component to its module (Doc 00 §7) and its port dependency (Doc 02 §1.1).

## Component → module → responsibility map

| C4 Component | Module (Doc 00 §7) | Ring | Depends on (port / component) | Kit source |
|---|---|---|---|---|
| **Ask Router** | `app/api/routers/ask.py` | Adapter (framework) | AskService | Doc 09 §1 |
| **Ingest Router** | `app/api/routers/ingest.py` | Adapter | IngestionService | Doc 09 §1 |
| **Schema Router** | `app/api/routers/schema.py` | Adapter | SchemaService | Doc 09 §1 |
| **Health Router** | `app/api/routers/health.py` | Adapter | GraphRepository, DocumentRetriever, Settings | Doc 09 §1 |
| **Composition Root** | `app/api/dependencies.py` | Adapter | *(constructs all concretions)* | Doc 09 §2 |
| **AskService** | `app/services/ask_service.py` | Application | ExpertFlow, structured logging | Doc 02 §4 |
| **IngestionService** | `app/services/ingestion_service.py` | Application | GraphRepository, DocumentRetriever | Doc 02 §4, Doc 05 §4 |
| **SchemaService** | `app/services/schema_service.py` | Application | GraphRepository | Doc 02 §4 |
| **ExpertFlow** | `app/agents/workflow.py` | Application | the six nodes below | Doc 02 §3 |
| **intent_node** | `app/agents/intent.py` | Application | LLMClient | Doc 06 §2 |
| **graph_retriever node** | `app/agents/nodes/graph_retriever.py` | Application | templates, cypher_generator, validator, ranker, GraphRepository | Doc 06 §3–5 |
| **doc_retriever node** | `app/agents/nodes/*` + `app/rag/retriever.py` | Application/Adapter | DocumentRetriever, LLMClient (query reformulation) | Doc 07 §3 |
| **merge_context node** | `app/agents/nodes/merge_context.py` | Application | *(pure — consumes GraphEvidence + DocEvidence)* | Doc 06 §6, Doc 07 §4 |
| **generation node** | `app/agents/nodes/generation.py` | Application | LLMClient, `app/prompts/agent_system.md` | Doc 08 §1–2 |
| **answer_validator node** | `app/agents/nodes/answer_validator.py` | Application | *(pure — recomputes rubric over evidence)* | Doc 08 §5 |
| **Cypher templates** | `app/graph/templates.py` | Application | *(none — data)* | Doc 06 §3.1 |
| **Cypher generator** | `app/graph/cypher_generator.py` | Application | LLMClient, SchemaService (whitelist) | Doc 06 §3.2 |
| **Cypher validator** | `app/graph/validator.py` | Application | SchemaService (whitelist) | Doc 06 §3.3 |
| **Ranker** | `app/graph/ranker.py` | Application | *(pure)* | Doc 06 §5 |
| **MemgraphRepository** | `app/graph/repository.py` | Adapter | Bolt driver *(only here)* | Doc 06 §4 |
| **ChromaRetriever** | `app/rag/retriever.py` | Adapter | `chromadb` *(only here)* | Doc 07 §3 |
| **Indexer** | `app/rag/indexer.py` | Adapter | `chromadb`, LLMClient.embed() | Doc 07 §2 |
| **LLM adapters** | `app/llm/{openai,gemini,anthropic,ollama}_client.py` | Adapter | vendor SDK *(only here)* | Doc 02 §1.1 |
| **Ports** | `app/repositories/ports.py` | Domain | *(defines the four Protocols)* | Doc 02 §1.1 |
| **Domain models** | `app/models/` | Domain | *(none)* | Doc 01 §3 |
| **Settings / Logging** | `app/utils/config.py`, `app/utils/logging.py` | Cross-cutting | `.env` (pydantic-settings) | Doc 02 §6 |

## How to read this against diagram 01

Diagram 01 (`docs/13-diagrams.md`) groups these into visual subgraphs: `client` (UI), `api`, `services`, `flow` (the LangGraph nodes), `ports`, `adapters`. This table is that grouping made precise — every box in diagram 01 has a row here with its concrete module path and its ring, so a contributor can go from "the picture" to "the file" without guessing.

## The two rules the map enforces visually

1. **Every arrow into an adapter (MemgraphRepository, ChromaRetriever, LLM adapters) originates from an application component that depends on a *port*, never on the adapter directly.** The composition root is the sole exception — it is *allowed* to name concretions, because wiring them is its entire job (Doc 09 §2).
2. **The three "pure" components** (merge_context, answer_validator, ranker, and the templates data) have no port dependencies — they are the most testable, most deterministic parts of the system, and their purity is why the ranker and validators can have exhaustive unit suites (Doc 11 §2) with no fakes at all.

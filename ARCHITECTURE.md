# Architecture — Entry Point

> A two-page map into the architecture. The authoritative specification is the kit (`docs/00`–`docs/13`); this page links the pieces together so a new contributor knows where to look. It does not restate the kit.

## The one thing to understand first

**RealEstate Expert is a Graph-First expert system, not a chatbot.** The Knowledge Graph is the source of truth; the LLM only understands the question and synthesizes the answer. The pipeline is always:

```
Question → Intent → KG Retrieval → Expansion → (Documents) → Context → LLM → Grounded Answer
```

— never `Question → LLM → Answer`. Everything below serves that principle. See [ADR-001](docs/adr/ADR-001-trilha-b-property-graph.md) and Doc 08 (the agent contract) for why.

## Layers (Clean Architecture)

Four rings, dependencies point inward (Doc 02 §1):

- **Domain** — entities (`Property`, `Neighborhood`, `UserProfile`…) and the four ports (`GraphRepository`, `DocumentRetriever`, `LLMClient`, `EvidenceSource`).
- **Application** — services (`AskService`, `IngestionService`, `SchemaService`) and the LangGraph `ExpertFlow` nodes.
- **Interface adapters** — `MemgraphRepository`, `ChromaRetriever`, the four LLM clients, API routers/schemas.
- **Frameworks & drivers** — FastAPI, Streamlit, Memgraph driver, ChromaDB, vendor SDKs, Docker.

The DIP rule (application depends on ports, never on drivers/SDKs) is enforced by an architecture test (Doc 11 §5), not left to discipline.

## The C4 views

| View | Where |
|---|---|
| System context (people + external systems) | [`docs/architecture/C4-01-system-context.md`](docs/architecture/C4-01-system-context.md) |
| Containers (compose services + volumes) | [`docs/architecture/C4-02-container.md`](docs/architecture/C4-02-container.md) |
| Component map (components → modules → ports) | [`docs/architecture/C4-03-component-map.md`](docs/architecture/C4-03-component-map.md) |
| Ask use-case activity/decision flow | [`docs/architecture/activity-ask-flow.md`](docs/architecture/activity-ask-flow.md) |
| Kit diagrams (component, sequence, state, KG schema, ports, deployment) | [`docs/13-diagrams.md`](docs/13-diagrams.md) |

## The pipeline

The GraphRAG + RAG pipeline, stage by stage with failure modes, is in [`docs/handbook/GRAPHRAG_GUIDE.md`](docs/handbook/GRAPHRAG_GUIDE.md). The anti-hallucination contract that governs the LLM's behavior is Doc 08; how grounding is enforced programmatically is in [`docs/handbook/AI_ENGINEERING.md`](docs/handbook/AI_ENGINEERING.md).

## Key decisions

All architectural decisions are recorded as ADRs — start at [`docs/adr/`](docs/adr/README.md). The load-bearing ones:

- [ADR-001](docs/adr/ADR-001-trilha-b-property-graph.md) — property graph (Trilha B) over RDF/OWL.
- [ADR-003](docs/adr/ADR-003-template-first-cypher.md) — template-first Cypher with validated LLM fallback.
- [ADR-004](docs/adr/ADR-004-kg-authoritative-over-documents.md) — the graph wins on conflict.
- [ADR-005](docs/adr/ADR-005-evidence-source-seam.md) — the `EvidenceSource` seam for the future ML price service.
- [ADR-006](docs/adr/ADR-006-embedded-chroma.md) — embedded ChromaDB.

## Design patterns

Which GoF patterns are adopted (and which are deliberately rejected), each with justification: [`docs/architecture/PATTERNS.md`](docs/architecture/PATTERNS.md).

## Extensibility — the one planned future change

A future ML price-estimation service integrates as a third `EvidenceSource` (`PriceModelSource`) without refactoring the core (Doc 00 §6.4, [ADR-005](docs/adr/ADR-005-evidence-source-seam.md)). The `USES_FEATURE`/`EXPLAINED_BY` graph relationships are declared but not loaded in v1 (Doc 01 §4.6). This is the only future extension the architecture is explicitly shaped to absorb; multi-agent and MCP support are noted as YAGNI-fenced in [`docs/handbook/AI_ENGINEERING.md`](docs/handbook/AI_ENGINEERING.md) §11.

## Where to go next

- Building something? → [`docs/handbook/`](docs/handbook/) (engineering standards, coding rules, graph/GraphRAG/prompt guides).
- Planning/tracking? → GitHub issues and milestones; branching/release rules in [`project/branching-and-releases.md`](project/branching-and-releases.md).
- Requirements? → [`docs/requirements/`](docs/requirements/).
- Lost in the docs? → [`docs/README.md`](docs/README.md) is the full index.

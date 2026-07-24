# Design Patterns — Evaluation Against the Kit Architecture

> All 20 Gang-of-Four patterns evaluated against *this* architecture (Docs 00–13). A pattern is adopted only where it solves a real problem the kit already implies — never for demonstration. Rejections are as informative as adoptions: they record *why* a plausible-looking pattern would be dead weight here, so nobody re-proposes it without new context.

## Part 1 — Adopted patterns

| Pattern | Where (module, Doc 00 §7) | Problem it solves | Benefits | Drawbacks / risks | Lands in phase |
|---|---|---|---|---|---|
| **Factory Method** | `app/llm/` provider factory driven by `Settings` | Which concrete `LLMClient` to build is known only at runtime from `.env` | Provider switch is config-only (NFR-005); consumers depend on the port | A factory can accrete provider-specific special-casing — keep it to construction only | 6 |
| **Abstract Factory** | *(borderline)* the same `app/llm/` factory produces both a `complete()`-capable and `embed()`-capable client per provider family | A provider family (e.g. OpenAI) supplies both chat and embedding models that should be chosen together | Keeps embedding + generation provider consistent (relevant to R8) | Only one "family axis" (provider) exists today — full Abstract Factory would be over-engineering; documented as the factory's dual-product responsibility, not a separate class hierarchy | 6 |
| **Adapter** | `MemgraphRepository`, `ChromaRetriever`, `OpenAI/Gemini/Anthropic/Ollama` clients | Vendor SDKs have incompatible, unstable interfaces the domain must not depend on | Isolates SDK churn to one module each; is what makes the DIP boundary + architecture test possible | Extra indirection — mitigated by keeping adapters thin (pure translation) | 6 |
| **Facade** | `AskService` | The API/UI needs one entry point, not knowledge of the 6-node ExpertFlow internals | Decouples HTTP layer from pipeline complexity; one mock in router tests | Can bloat into logic — kept to orchestration + trace/logging only (Doc 02 §4) | 9 |
| **Strategy** | ranking-per-intent in `app/graph/ranker.py`; retrieval strategies behind `EvidenceSource` (GraphRAG vs Document vs future PriceModel) | Different intents rank by different formulas; different evidence kinds retrieve differently | New intent = new scoring branch without touching validator/retriever; new evidence source = new strategy | Strategy proliferation — bounded by the fixed intent taxonomy (Doc 06 §2) | 7, (EvidenceSource seam: 6/9) |
| **Template Method** | the retrieval-pipeline skeleton across LangGraph nodes (fixed stage order: acquire → validate → traverse → expand → rank) | Every graph-retrieval run follows the same skeleton with per-intent variation in steps | Consistent instrumentation/trace per stage; a new intent slots into the skeleton | Rigid if the skeleton itself must change — but the skeleton is the kit's fixed pipeline (Doc 06 §1) | 7 |
| **Builder** | `merge_context_node` (context block builder, Doc 06 §6) | The grounding block is assembled incrementally (graph facts, then docs, then conflicts) with a token budget and pruning order | Step-by-step, testable construction; avoids a mega-constructor | None significant — output is an immutable string block | 9 |
| **Chain of Responsibility** | `app/graph/validator.py` (the 5 Cypher checks); `answer_validator_node` (the 5 answer checks) | Multiple independent checks, each able to reject before the next runs | Each check is individually testable (the exhaustive suites, Doc 11 §2); new check = new link (Open/Closed) | Order matters and must be documented (it is, in Doc 06 §3.3 / Doc 08 §5) | 7 (cypher), 9 (answer) |
| **Command** | validated-query execution objects passed from validator to `MemgraphRepository` | A query + its params + its provenance (template vs LLM) travel as one validated unit to execution | Execution can't happen on an unvalidated string; the command carries what the trace needs | Light — essentially a validated DTO; don't over-formalize into an undo/queue framework (not needed) | 7 |
| **Observer** | structured logging / trace events emitted per node (Doc 06 §7) | Multiple consumers (logs, the `trace` returned to the UI) react to the same per-stage events | New trace consumer without touching pipeline logic | Async observers can hide latency — keep logging non-blocking | 7–9 |
| **Singleton** *(module-level, not classic GoF)* | `Settings` via `pydantic-settings`; the schema cache in `SchemaService` | One config instance; one cached schema snapshot per process | Simple, testable (injected, not global-accessed) | **Explicitly not the classic GoF Singleton** — it's a module-level/DI-provided single instance, never a `getInstance()` global; called out so nobody "upgrades" it into a hidden global | 2 (Settings), 6 (schema cache) |
| **Iterator** *(language-level)* | traversal over Memgraph result rows / Chroma results | Iterating heterogeneous result sets | Native Python iterables — no custom Iterator class | **Noted as language-level, not an implemented pattern** — implementing a GoF Iterator here would reinvent the language | n/a |

### Honestly-evaluated "maybe" adoptions

| Pattern | Verdict | Reasoning |
|---|---|---|
| **Decorator** | **Deferred (YAGNI-fenced)** | An LLM caching/metrics wrapper around `LLMClient` is the textbook use. But v1 has no caching requirement (demo-scale, Doc 04 §6) and metrics are handled by the Observer/trace already. Adding a decorator now = dead code (Coding Standard §1.9). Reconsider via ADR if real LLM cost/latency pressure appears. |
| **Proxy** | **Deferred (YAGNI-fenced)** | Same locus as Decorator — a caching Proxy over `LLMClient` or `GraphRepository`. Same verdict: no caching need in v1; the `SchemaService` cache is a plain in-process cache, not a Proxy over the repository. Revisit only with a measured need. |

## Part 2 — Rejected patterns

| Pattern | One-line reason for rejection |
|---|---|
| **Interpreter** | The system uses Cypher (an existing language) — it builds no custom DSL to parse, so there is no grammar to interpret. |
| **Visitor** | Operations over the retrieved subgraph (rank, expand, serialize) are few and stable; Visitor pays off only with a growing set of operations over a fixed structure, which isn't the case. |
| **Mediator** | LangGraph *is* the mediator between pipeline nodes (explicit state graph, Doc 02 §3) — a hand-rolled Mediator would duplicate the framework. |
| **Flyweight** | Domain data volume (course-scale, Doc 01 §6) never makes shared-object memory optimization worthwhile. |
| **Composite** | The geographic hierarchy (neighborhood → city) is modeled as graph relationships (`BELONGS_TO`), which expresses part-whole more naturally than an in-memory object tree. |
| **Prototype** | Configurations are declarative (`.env` + `Settings`); nothing needs runtime object cloning. |
| **State** *(as a GoF object pattern)* | The pipeline's state transitions are LangGraph's job (Doc 13 diagram 03); modeling them a second time as GoF State objects would duplicate the workflow engine. |
| **Memento** | No undo/checkpoint requirement in a single-turn, read-only request path (Doc 08 §1). |
| **Bridge** | The port/adapter split (DIP) already decouples abstraction from implementation for every backing service; a separate Bridge would be the same seam under another name. |

## Part 3 — How this maps to the ADRs

Three of these patterns are load-bearing enough to be their own accepted decisions rather than just table rows:

- **Adapter + DIP ports** → the architectural spine, formalized across ADR-005 (`EvidenceSource` seam) and enforced by the import-boundary test (Doc 11 §5).
- **Strategy (`EvidenceSource`)** → ADR-005 specifically: it is the seam the future ML price service plugs into (Doc 00 §6.4).
- **Chain of Responsibility + Template Method (validation-gated, template-first Cypher)** → ADR-003 (template-first Cypher generation with LLM fallback + validation).

See [`../adr/`](../adr/) for those decisions in full.

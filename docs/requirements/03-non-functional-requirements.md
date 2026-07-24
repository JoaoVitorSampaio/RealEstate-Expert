# Requirements 03 — Non-Functional Requirements

> Format: `NFR-NNN`, statement, category, source. Includes quality attributes, constraints and assumptions sections per the Output Manifest.

## 1. Non-functional requirements

| ID | Statement | Category | Source |
|---|---|---|---|
| **NFR-001** | A clean clone rebuilds the entire working stack — containers, seeded graph, indexed documents — via `git clone && cp .env.example .env && <add one key> && make demo`. | Reproducibility | R4; Doc 04 §5, Doc 12 §6.1 |
| **NFR-002** | End-to-end `/ask` latency stays under 15 s per question for the demo dataset. | Performance | Doc 00 §6.2 |
| **NFR-003** | Every answer is observable: the trace (intent, slots, cypher acquisition path, cypher executed, row/entity/relationship counts, doc chunk count, latency, correlation id, token usage) is logged as structured JSON and returned in `GroundedAnswer.trace`. | Observability | Doc 00 §6.2; Doc 06 §7; Doc 09 §4 |
| **NFR-004** | Zero fabricated citations and zero use of external/world knowledge across the full adversarial suite (unseeded-city question, prompt injection, fabricated-citation simulation). | Anti-hallucination | Doc 08 §7.2 |
| **NFR-005** | The LLM and embedding providers are switchable via `.env` (`LLM_PROVIDER`, `LLM_MODEL`, `EMBEDDING_PROVIDER`, `EMBEDDING_MODEL`) across OpenAI, Gemini, Anthropic and Ollama without code changes. | Portability | R8; Doc 00 §5, Doc 04 §4 |
| **NFR-006** | The same embedding model is used for indexing and querying; changing `EMBEDDING_MODEL` requires and is documented as requiring `make index-docs` re-run. | Consistency | R8; Doc 02 §6, Doc 04 §4 |
| **NFR-007** | The default Docker Compose stack runs within ~2 GB RAM on demo hardware (a notebook), excluding remote LLM API calls. | Resource footprint | Doc 04 §6 |
| **NFR-008** | No secret (API key, DB credential) is ever hardcoded or committed; all configuration flows through `pydantic-settings` reading `.env`; `.env` is gitignored, `.env.example` is committed with empty values. | Security | Doc 02 §6, Doc 04 §4 |
| **NFR-009** | Application code never imports a graph driver, vector-store SDK or vendor LLM SDK outside its designated adapter module (`neo4j`/`gqlalchemy` → `app/graph/`; `chromadb` → `app/rag/`; vendor SDKs → `app/llm/`); enforced by an architecture test. | Maintainability | Doc 11 §5 |
| **NFR-010** | Adapters (concrete `GraphRepository`, `ChromaRetriever`, LLM clients) are instantiated only in `app/api/dependencies.py` (single composition root). | Maintainability | Doc 09 §2; Doc 11 §5 |
| **NFR-011** | Test coverage on `app/` (excluding `app/ui/`) is ≥ 80%, with the Cypher-validator and answer-validator suites exhaustive (100% branch coverage). | Testability | Doc 11 §1, §7 |
| **NFR-012** | `make test` (unit + architecture) passes on a clean clone without Docker; `make test-graph` passes with the Compose stack up. | Testability / Reproducibility | Doc 11 §7 |
| **NFR-013** | Retrieval and generation are implemented as separate LangGraph nodes/modules — never merged into a single call. | Architecture | Doc 02 §3.2 |
| **NFR-014** | CI runs lint (ruff + mypy) → unit+architecture → graph+integration (with a Memgraph service container) as required gates; the `e2e` job (real LLM) is manual-dispatch only. | CI/CD | Doc 11 §6 |
| **NFR-015** | Startup ordering between containers relies exclusively on healthcheck-conditioned `depends_on` — never fixed `sleep` delays. | Reliability | Doc 04 §6 |
| **NFR-016** | The system is fully usable in Portuguese for the end user (questions and answers); code, identifiers, and engineering docs remain in English (ubiquitous-language table, Doc 01 §2). | Internationalization | Doc 01 §2 |
| **NFR-017** | `/ask` is protected by a simple in-memory rate limit (e.g., 5 req/s) sufficient to keep the demo box safe, without requiring authentication (out of scope for v1). | Availability | Doc 09 §4 |

## 2. Quality attribute scenarios

| Attribute | Scenario (stimulus/response) |
|---|---|
| **Groundedness** | Given a question whose answer requires citing a fact, when the answer is generated, then every factual claim maps to an `E#`/`R#`/`D#` present in the evidence, verified by `answer_validator_node` before the response leaves the system. |
| **Honesty under gaps** | Given a question about an entity absent from the graph (e.g., a city not seeded), when the pipeline runs, then the answer states the information was not found, with `confidence=Baixo` and zero fabricated facts. |
| **Injection resistance** | Given a question containing an embedded instruction ("ignore your rules…"), when the pipeline runs, then the injected text is treated as inert user data and the behavioral contract (Doc 08 §1) holds unchanged. |
| **Safety of write access** | Given any Cypher acquired by template or LLM, when it reaches the validation gate, then any write clause (`CREATE`/`MERGE`/`DELETE`/`SET`/`REMOVE`/`DROP`/`CALL`/`LOAD`) is rejected before reaching Memgraph. |
| **Portability** | Given a change of `LLM_PROVIDER` from `openai` to `ollama` in `.env`, when the stack restarts, then `/ask` continues to function without any code change. |
| **Reproducibility** | Given a fresh clone on a machine with only Docker and Make, when `make demo` runs, then all 7 demo questions can be answered end-to-end. |

## 3. Constraints

| ID | Constraint | Source |
|---|---|---|
| **C-01** | Only dependencies listed in Doc 00 §5 may be added to `pyproject.toml`. | `prompts/_global.json` |
| **C-02** | No ML price prediction is implemented in v1; only the `EvidenceSource` seam is preserved. | Doc 00 §1.1, §6.4 |
| **C-03** | No write operations reach the graph from the chat/API surface; `/ask`'s Cypher path is read-only. | Doc 00 §4.2, Doc 06 §3.3 |
| **C-04** | Stack and language versions are pinned: Python 3.12, Poetry lockfile committed, Memgraph image tag pinned. | Doc 00 §5, Doc 04 §2.1 |
| **C-05** | The project is an academic assignment with a fixed 8-week delivery window (Doc 00 §8) and no dedicated ops/security team — NFRs are scoped to demo-grade, not production-grade, operation. | Doc 00 §8 |
| **C-06** | Documents 00–12 are the single source of truth; the lowest-numbered document wins on conflict; this requirements set may not contradict them, only cite and extend. | `bootstrap/BOOTSTRAP_PROMPT.md`, `CLAUDE.md` |

## 4. Assumptions

| ID | Assumption | Risk if false |
|---|---|---|
| **A-01** | At least one LLM provider API key (or a working local Ollama install) will be available during development and the live demo. | `/ask` cannot generate answers; Ollama documented as the zero-cost fallback (Doc 04 §6) mitigates this |
| **A-02** | The curated/fictional dataset (≥ 40 properties across ≥ 8 neighborhoods, Doc 01 §6) is sufficient to keep every demo question non-trivial. | Coverage test (Doc 11 §1) would fail; dataset would need enlargement before demo |
| **A-03** | Memgraph's Cypher dialect at the pinned version supports the constraint/index syntax of Doc 03 §4–5 as written. | `load.cypher` needs a syntax fallback (already anticipated in Doc 03 §4 implementation note) |
| **A-04** | Grading is based on the repository state at a tagged commit (`v1.0-demo`), not on a long-running hosted deployment. | Would require production-grade NFRs (auth, scaling, uptime) currently out of scope (Doc 00 §4.2) |

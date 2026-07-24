# Requirements 04 — Actors & Personas

## 1. Actors

| Actor | Type | Description | Interacts via |
|---|---|---|---|
| **End User (prospective buyer/renter/investor)** | Human | Asks natural-language questions about João Pessoa real estate to inform a purchase, rental or investment decision. | Streamlit UI (Doc 10) or `POST /ask` directly |
| **Course Evaluator (professor/grader)** | Human | Verifies R1–R8 are satisfiable and runs the live demo script. | README quickstart, `docs/demo-roteiro.md`, repository inspection |
| **Data Curator (project team, during development)** | Human | Curates the seed dataset and its provenance, runs ingestion. | `make seed`, `make index-docs`, `POST /ingest/*` |
| **LLM Provider** | External system | Performs intent classification, Cypher fallback generation, and answer synthesis/embeddings, behind the `LLMClient` port. | HTTPS API (OpenAI / Gemini / Anthropic / Ollama) |
| **Memgraph** | Internal system | Stores and serves the Knowledge Graph. | Bolt protocol, behind `GraphRepository` |
| **ChromaDB** | Internal system | Stores and serves document embeddings for RAG. | Embedded client, behind `DocumentRetriever` |
| **Future ML Price-Estimation Service** | External system (not implemented) | Would supply price estimates as one more `EvidenceSource`. | HTTPS API, behind a future `PriceModelSource` adapter (Doc 00 §6.4) |

## 2. Demo personas (seeded via `profiles.csv`, Doc 05 §5)

These are not fictional "UX personas" only — they are literal `UserProfile` nodes loaded into the graph, so profile-driven recommendation (`profile_recommendation` intent, Doc 06 §2) is a real traversal, not a mock.

### 2.1 `user-ana`

| Attribute | Value |
|---|---|
| Profile | Couple, no children, works in Centro, renting, budget R$ 2,500, no pet |
| Demo purpose | Exercises the **commute rule** (Doc 01 §5 rule 6) — `WORKS_IN` a neighborhood, prefer properties in the same or `SERVED_BY`-connected neighborhoods |
| Traversal exercised | Q5 (Doc 03 §7) |

### 2.2 `user-bruno`

| Attribute | Value |
|---|---|
| Profile | Family, 2 small children, buying, budget R$ 450,000, has a car, has a pet |
| Demo purpose | Exercises the **family fit rule** (security + schools + hospitals), the **pet rule**, and **financing eligibility** together |
| Traversal exercised | Q2, Q7, Q6 variants |

### 2.3 `user-carla`

| Attribute | Value |
|---|---|
| Profile | Investor, budget R$ 700,000, focused on appreciation, prefers beach-adjacent areas |
| Demo purpose | Exercises the **investment fit rule** (appreciation rate, infrastructure, builder reputation) |
| Traversal exercised | Q4 |

## 3. Actor ↔ use case map

See [`06-use-cases.md`](06-use-cases.md) for full flows. Summary:

| Actor | Use cases |
|---|---|
| End User | UC-ask, UC-demo |
| Course Evaluator | UC-demo |
| Data Curator | UC-seed-graph, UC-index-documents |
| LLM Provider | participates in UC-ask (intent, generation) as a collaborating system, never as initiator |

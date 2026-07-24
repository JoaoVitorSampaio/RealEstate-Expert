# Document 00 — Project Overview

> **RealEstate Expert** — An Expert System for Real Estate Recommendation using Knowledge Graphs, LLMs and GraphRAG
>
> **Status:** Specification — Phase 0
> **Audience:** AI coding agent (Codex) acting as a Principal Software Engineer, and human reviewers
> **Rule for the agent:** This document defines the project. **Do not implement anything yet.**

---

## 1. Purpose

Build an **Expert System** for the real estate domain (purchase, rental and investment recommendation) that answers natural-language questions the way an experienced realtor would — and **grounds every answer in an explicit Knowledge Graph**.

The system must:

1. Model domain knowledge as a **property graph** (Trilha B) in **Memgraph**, queried with **Cypher**.
2. Retrieve context by traversing the graph (**GraphRAG**).
3. Complement graph context with domain documents via classic **RAG** (vector search over PDFs).
4. Use an **LLM** as the natural-language interface and synthesis engine — never as the source of truth.
5. Justify every answer by explicitly citing the **entities and relationships** that support it, plus a confidence level (High / Medium / Low).
6. Be **demonstrable live**: user types a question in Portuguese, system returns a grounded, explained answer.

### 1.1 What this system is NOT

- It is **not** a price-prediction model. A separate Machine Learning project (price regression) already exists and is **out of scope**. The architecture must, however, be prepared to consume that model later as an **external API service** without refactoring the core (see §6.4).
- It is **not** a SQL-style property catalog with filters. The value proposition is **multi-hop reasoning over relationships** plus **explainability** — things a relational filter cannot provide.

---

## 2. Academic Context and Evaluation Criteria

This project is an Expert Systems course assignment (UFPB). The following criteria are **hard requirements** and must be verifiable in the final repository:

| # | Requirement | Where it is satisfied |
|---|---|---|
| R1 | Knowledge base modeled as a Knowledge Graph — **Trilha B: property graph** (nodes, edges, properties), queried in **Cypher**, stored in **Memgraph (Docker)** | Docs 03, 04; `graph/` directory |
| R2 | The graph must **model knowledge**, not merely store data: explicit schema (labels, relationships, properties) documented in the report | Doc 03 (full schema spec) |
| R3 | **Coverage** sufficient to sustain the demo questions | Doc 03 §8 (question → traversal mapping) |
| R4 | **Reproducible load scripts**: anyone cloning the repo can rebuild the graph | Docs 04, 05; `graph/load.cypher`, seed CSVs, `make seed` |
| R5 | **Data sources identified** (own curation, Wikidata, public datasets) | Doc 05; `data/SOURCES.md` |
| R6 | System combines **KG + LLM + RAG and/or GraphRAG** | Docs 02, 06, 07 |
| R7 | **Live demo**: natural-language question → answer grounded in the graph | Doc 10 (Streamlit UI), Doc 09 (demo script) |
| R8 | Suggested stack respected: LangChain/LangGraph, Chroma or FAISS, Gemini/Anthropic/OpenAI (Ollama as free local alternative), consistent embeddings | §5 below |

**Why Trilha B (property graph) and not Trilha A (RDF/OWL):** the real estate domain is relationship-rich (proximity, amenities, financing, builder, neighborhood indices) rather than hierarchy-heavy; it does not require OWL inference. A property graph in Memgraph integrates directly with GraphRAG pipelines and Cypher generation by the LLM. This justification must appear in the final report.

---

## 3. Domain

Residential real estate in **João Pessoa, PB, Brazil** (fictional but realistic dataset contextualized in real neighborhoods: Cabo Branco, Manaíra, Bancários, Tambaú, Centro, Bessa, Altiplano — including proximity to UFPB, beaches, hospitals and shopping malls).

The expert system answers questions such as:

- "Quero morar perto da UFPB gastando até R$ 2.000."
- "Tenho filhos pequenos. Qual bairro seria melhor?"
- "Vale a pena comprar esse apartamento para investir?"
- "Quais imóveis aceitam financiamento Minha Casa Minha Vida?"
- "Quais apartamentos oferecem o melhor custo-benefício para quem trabalha no centro?"
- "Quais imóveis permitem pets e ficam próximos a parques?"

The complete domain model (entities, relationships, properties) is specified in **Document 01**.

---

## 4. Scope

### 4.1 In scope (v1)

- Property graph in Memgraph with explicit schema, constraints and indexes.
- Seed dataset (CSV) + reproducible ingestion pipeline.
- GraphRAG pipeline: intent detection → Cypher generation → validated traversal → context building.
- Classic RAG over domain documents (Plano Diretor excerpts, Lei do Inquilinato, Minha Casa Minha Vida rules, condominium regulations) with ChromaDB.
- LangGraph workflow orchestrating retrieval → merge → generation → validation.
- Restrictive expert agent (see §7 — agent contract).
- FastAPI backend + Streamlit single-page chat UI showing the answer, the entities used, the relationships used, and confidence level.
- Pytest test suite, Docker Compose deployment, professional README.

### 4.2 Out of scope (v1)

- Price prediction (ML) — future integration only.
- User authentication, multi-tenancy, production hardening.
- Real scraped listings (dataset is curated/fictional with identified sources).
- Write operations on the graph from the chat interface.

---

## 5. Technology Stack

| Layer | Technology | Notes |
|---|---|---|
| Language | Python 3.12 | full typing (`mypy` strict where practical) |
| Dependency mgmt | Poetry | lockfile committed |
| API | FastAPI + Pydantic v2 | request/response schemas, DI via `Depends` |
| Orchestration | LangGraph (+ LangChain core) | explicit state machine, retrieval separated from generation |
| Knowledge Graph | Memgraph (Docker) + Cypher | official `memgraph/memgraph` image; `neo4j`-compatible Bolt driver via `gqlalchemy` or `neo4j` driver |
| Vector store | ChromaDB | persisted volume; used only by the document-RAG branch |
| LLM | Provider-agnostic abstraction: **OpenAI / Gemini / Anthropic / Ollama** | selected via `.env` (`LLM_PROVIDER`, `LLM_MODEL`); default configurable; Ollama documented as the zero-cost local path |
| Embeddings | Same provider family as LLM when possible (e.g., `gemini-embedding-001` or `text-embedding-3-small`) | **the same embedding model must be used for indexing and querying** |
| UI | Streamlit | single page chat |
| Tests | Pytest (+ pytest-asyncio) | unit, graph, integration |
| Quality | Ruff (lint + format), Mypy, pre-commit | CI-ready |
| Packaging | Docker + docker-compose | one-command bootstrap |

---

## 6. Architecture Summary

Full details in **Document 02**. High level:

```
User
 │
Streamlit UI
 │  HTTP
FastAPI (app/api)
 │
LangGraph Flow (app/agents)
 ├── Intent Analyzer
 ├── GraphRAG branch ──► Memgraph (Cypher)
 ├── Document RAG branch ──► ChromaDB
 ├── Context Builder (merge + grounding)
 ├── LLM (provider-agnostic)
 └── Answer Validator (citations + confidence)
 │
Grounded Answer + Entities + Relationships + Confidence
```

### 6.1 Architectural principles

- **Clean Architecture**: domain core independent of frameworks; adapters at the edges.
- **SOLID** throughout; especially DIP — the agent depends on `GraphRepository` / `DocumentRetriever` / `LLMClient` **interfaces**, never on Memgraph/Chroma/OpenAI concretions.
- **Repository Pattern** for graph and vector access.
- **Service Layer** between API and agents.
- **Dependency Injection** (constructor injection + FastAPI `Depends`).
- **Retrieval strictly separated from Generation.**
- Configuration via `.env` (never hardcoded); structured logging; deterministic seeds where applicable.

### 6.2 Non-functional requirements

- Reproducibility: `docker compose up` + `make seed` rebuilds everything from a clean clone.
- Observability: every answer logs the Cypher executed, nodes/edges retrieved, documents retrieved, and token usage.
- Latency target for demo: < 15 s per question end-to-end.

### 6.3 Anti-hallucination contract (summary — full spec in Doc 08)

The agent must: never invent information; never use external knowledge; answer exclusively from retrieved context; prioritize the Knowledge Graph when it conflicts with documents; explain reasoning using only retrieved relationships; state clearly when information was not found; answer in Portuguese; be objective; use bullet lists when helpful; explicitly cite the entities and relationships that grounded the answer; always report confidence (Alto / Médio / Baixo).

### 6.4 Future ML integration (design constraint, not a feature)

A future `PriceEstimationService` will call an external ML API and feed its output into the Context Builder as one more evidence source (with an `Explicacao`/feature-attribution pattern in the graph). v1 must keep a clear seam for this: the Context Builder accepts a list of `EvidenceSource` objects, of which GraphRAG and RAG are the first two implementations.

---

## 7. Repository Structure (target)

```
real-estate-expert/
├── app/
│   ├── api/            # FastAPI routers, schemas (Pydantic)
│   ├── agents/         # LangGraph nodes, state, workflow
│   ├── graph/          # graph repository, Cypher generation, validation
│   ├── rag/            # chunking, embeddings, Chroma retriever
│   ├── services/       # service layer (AskService, IngestionService)
│   ├── repositories/   # interfaces + concrete adapters
│   ├── prompts/        # versioned prompt templates
│   ├── models/         # domain entities (dataclasses / Pydantic)
│   ├── schemas/        # API request/response models
│   └── utils/          # logging, config
├── graph/
│   ├── schema.cypher
│   ├── constraints.cypher
│   ├── indexes.cypher
│   └── load.cypher
├── data/
│   ├── csv/            # seed datasets
│   ├── documents/      # PDFs for RAG
│   └── SOURCES.md      # data provenance (requirement R5)
├── docs/               # documents 00–12 (this kit)
├── prompts/            # phase01.json … phase12.json (Codex prompts)
├── tests/
├── docker/
├── docker-compose.yml
├── pyproject.toml
├── .env.example
├── Makefile
└── README.md
```

---

## 8. Delivery Roadmap (8 weeks)

| Week | Goal |
|---|---|
| 1 | Architecture, documentation, domain modeling (Docs 00–02) |
| 2 | Memgraph schema, constraints, indexes, Docker (Docs 03–04) |
| 3 | Dataset curation + ingestion + graph loaded (Doc 05) |
| 4 | Document base, chunking, embeddings, ChromaDB (Doc 07) |
| 5 | GraphRAG pipeline with LangGraph (Doc 06) |
| 6 | LLM integration, agent contract, grounded answers (Doc 08) |
| 7 | Streamlit UI + FastAPI + tests (Docs 09–11) |
| 8 | Final docs, demo script, deployment polish (Doc 12) |

---

## 9. How the AI Agent (Codex) Will Work

The agent is treated as a **senior developer on the team**:

1. Documents 00–12 are the **single source of truth**. When a prompt conflicts with a document, the document wins; when documents conflict, the lowest-numbered document wins unless explicitly amended.
2. Development proceeds in **small phases**, one prompt per phase (`prompts/phaseNN.json`). Each prompt defines: context, objective, acceptance criteria, files to create, architecture rules, restrictions.
3. The agent must **never**: skip a phase, implement beyond the phase scope, invent requirements, add dependencies not listed in the stack, or generate placeholder/dead code.
4. Every phase ends with the agent reporting what was created and which acceptance criteria were met.

---

**End of Document 00. Do not implement anything yet. Proceed to Document 01 (Domain Model).**

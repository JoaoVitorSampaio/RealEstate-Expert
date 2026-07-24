# Document 04 — Database & Docker Infrastructure

> **RealEstate Expert** — Specification, Phase 4
> **Depends on:** Documents 00–03
> **Rule for the agent:** This document specifies the container infrastructure. Implementation happens in Prompt 04 (Docker only — nothing else).

---

## 1. Deliverables this document specifies

```
docker-compose.yml
docker/
├── api.Dockerfile
├── ui.Dockerfile
└── memgraph/            # optional init helpers
.env.example
Makefile                 # bootstrap targets
```

---

## 2. Services

### 2.1 `memgraph`

| Item | Value |
|---|---|
| Image | `memgraph/memgraph-mage:<pinned>` (MAGE variant: includes graph algorithms; fall back to `memgraph/memgraph` if image size is a concern) |
| Ports | `7687:7687` (Bolt) |
| Volumes | `memgraph_data:/var/lib/memgraph` — durability across restarts; `./graph:/graph:ro` and `./data/csv:/data/csv:ro` — so `LOAD CSV` and `mgconsole < file` work inside the container |
| Healthcheck | `echo 'RETURN 1;' \| mgconsole` — interval 10s, retries 10, start_period 30s |
| Restart | `unless-stopped` |

**Version pinning is mandatory** (requirement R4 — reproducibility): the tag is chosen at implementation time, recorded in `docker-compose.yml` and in the README, and the constraint syntax of Doc 03 §4 is validated against it.

### 2.2 `lab` (optional, dev-only, behind a compose profile `dev`)

`memgraph/lab:<pinned>`, port `3000:3000`, connects to `memgraph`. Used to visually inspect the graph during development and during the live demo ("mostrar o caminho percorrido no grafo").

### 2.3 `api`

| Item | Value |
|---|---|
| Build | `docker/api.Dockerfile` — multi-stage: `python:3.12-slim` builder installs Poetry + deps into a venv; runtime stage copies the venv only; non-root user |
| Ports | `8000:8000` |
| Depends on | `memgraph` (condition: `service_healthy`) |
| Volumes | `./data:/app/data:ro`, `chroma_data:/app/chroma` |
| Env | from `.env` (see §4) |
| Healthcheck | `GET /health` |
| Command | `uvicorn app.api.main:app --host 0.0.0.0 --port 8000` |

### 2.4 `ui`

| Item | Value |
|---|---|
| Build | `docker/ui.Dockerfile` (same base pattern) |
| Ports | `8501:8501` |
| Depends on | `api` (healthy) |
| Env | `API_BASE_URL=http://api:8000` |
| Command | `streamlit run app/ui/main.py --server.port 8501 --server.address 0.0.0.0` |

### 2.5 ChromaDB

**No separate container in v1.** Chroma runs embedded in the `api` process with `PersistentClient(path=CHROMA_DIR)` backed by the `chroma_data` volume (ADR-006). Rationale: one less service, zero network config, sufficient for a course demo. The `DocumentRetriever` port makes swapping to client/server Chroma trivial later.

---

## 3. Volumes & Networks

```
volumes:
  memgraph_data:
  chroma_data:
networks:
  default:            # single bridge network; service-name DNS
```

---

## 4. `.env.example` (canonical keys)

```
# LLM
LLM_PROVIDER=openai            # openai | gemini | anthropic | ollama
LLM_MODEL=gpt-4o-mini
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
OPENAI_API_KEY=
GEMINI_API_KEY=
ANTHROPIC_API_KEY=
OLLAMA_BASE_URL=http://host.docker.internal:11434

# Graph
MEMGRAPH_URI=bolt://memgraph:7687
MEMGRAPH_USER=
MEMGRAPH_PASSWORD=

# RAG
CHROMA_DIR=/app/chroma
TOP_K_DOCS=4
CHUNK_SIZE=800
CHUNK_OVERLAP=120

# GraphRAG
MAX_GRAPH_HOPS=2
CYPHER_ROW_LIMIT=25

# App
LOG_LEVEL=INFO
API_BASE_URL=http://api:8000
```

Rules: `.env` is gitignored; `.env.example` committed with empty secrets; config loaded exclusively through `pydantic-settings` (Doc 02 §6). The **embedding consistency rule** (R8) means `EMBEDDING_MODEL` changes require `make index-docs` re-run — stated in README.

---

## 5. Makefile targets (bootstrap contract)

| Target | Action |
|---|---|
| `make up` | `docker compose up -d --build` |
| `make seed` | run `graph/constraints.cypher`, `indexes.cypher`, `load.cypher` via `mgconsole` inside the `memgraph` container |
| `make index-docs` | `POST /ingest/documents` (or CLI entrypoint) — chunk + embed + persist to Chroma |
| `make demo` | `up` + `seed` + `index-docs` — the one-command clean-clone bootstrap of requirement R4 |
| `make test` | run pytest inside the api image |
| `make down` / `make nuke` | stop / stop + remove volumes |

Acceptance criterion (verified in Doc 11/12): on a machine with only Docker + Make, `git clone && cp .env.example .env && <add one API key> && make demo` yields a working system.

---

## 6. Operational notes

- **Startup ordering** is handled exclusively via healthcheck-conditioned `depends_on` — never `sleep`.
- **Ollama path**: Ollama is *not* composed as a service (GPU/host specifics vary); the documented free path is host-installed Ollama reached via `OLLAMA_BASE_URL`. README gets a short section.
- **Resource footprint** target: default stack runs in < 2 GB RAM (demo on a notebook).
- Logs of all services accessible via `docker compose logs -f`; api logs are structured JSON (Doc 02 §6).

---

**End of Document 04. Next: Document 05 (Data & Ingestion).**

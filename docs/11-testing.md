# Document 11 — Testing

> **RealEstate Expert** — Specification, Phase 11
> **Depends on:** Documents 00–10
> **Rule for the agent:** Implemented in Prompt 11 (`tests/` — nothing else). Pytest + pytest-asyncio; coverage goal ≥ 80% on `app/` excluding `app/ui/`.

---

## 1. Test pyramid & directory layout

```
tests/
├── unit/            # fast, no I/O — fakes for every port
│   ├── test_intent_parsing.py
│   ├── test_cypher_validator.py        # the safety-critical suite
│   ├── test_templates.py
│   ├── test_ranker.py
│   ├── test_context_builder.py
│   ├── test_answer_parser.py
│   ├── test_answer_validator.py        # incl. confidence downgrade
│   └── test_config.py
├── graph/           # require Memgraph (docker) — marker: @pytest.mark.graph
│   ├── test_schema_load.py             # constraints/indexes apply cleanly, idempotent
│   ├── test_seed_integrity.py          # counts, required props, referential integrity
│   ├── test_coverage_map.py            # Doc 03 §8 minimum-results table
│   └── test_repository.py              # traversal + expansion + paths
├── integration/     # full flow, LLM faked — marker: @pytest.mark.integration
│   ├── test_ask_flow.py                # 7 golden questions end-to-end
│   ├── test_not_found_flow.py
│   ├── test_conflict_flow.py
│   └── test_api_errors.py
├── architecture/
│   └── test_boundaries.py              # import rules (Docs 02/06/07/09/10)
├── e2e/             # optional, real LLM — marker: @pytest.mark.e2e, skipped in CI
│   └── test_live_demo_script.py
├── fakes/           # FakeGraphRepository, FakeDocumentRetriever, FakeLLMClient
└── conftest.py
```

Markers registered in `pyproject.toml`; default `pytest` run = unit only; `make test` = unit + architecture; `make test-graph` spins the compose stack first.

## 2. The safety-critical suites (must be exhaustive)

### 2.1 `test_cypher_validator.py`
Parametrized cases: every forbidden clause (`CREATE`, `MERGE`, `DELETE`, `DETACH DELETE`, `SET`, `REMOVE`, `DROP`, `CALL`, `LOAD CSV`) in upper/lower/mixed case and mid-query; unknown label; unknown relationship type; unknown property in `WHERE`; missing `LIMIT` (assert appended); `LIMIT 9999` (assert capped); inline user-string literal (assert rejected); variable-length `*1..9` (assert capped/rejected); a valid template for each intent (assert passes untouched).

### 2.2 `test_answer_validator.py`
Fabricated citation (`E99` not in evidence) → reject; empty evidence + factual claim → reject; empty evidence + proper not-found → pass with `Baixo`; stated `Alto` with rubric-`Médio` evidence → downgraded; missing output section → corrective retry path; second failure → safe degradation object.

## 3. Golden-answer integration tests (`test_ask_flow.py`)

For each of the 7 demo questions (Doc 03 §8), with `FakeLLMClient` returning canned intent JSON + a format-valid answer template:
- assert intent classified as expected;
- assert **template** acquisition path;
- assert `row_count >=` coverage minimum (real seeded Memgraph);
- assert response cites ≥ 1 entity + ≥ 1 relationship that exist in the evidence;
- assert confidence per rubric.

Golden files (`tests/golden/*.json`) pin the expected intent, cypher template id and minimum counts — reviewable diffs when the domain evolves.

## 4. Fakes (contract-tested)

Each fake implements its port `Protocol` and is covered by a shared contract test also run against the real adapter (graph marker) — guaranteeing fakes don't drift from reality. `FakeLLMClient` supports scripted responses per call-index and records prompts for assertions (e.g., "context block contained `[E1]`", "doc section absent for non-doc intents" — Doc 07 acceptance 3).

## 5. Architecture tests (`test_boundaries.py`)

Grep/AST import checks:
- `neo4j|gqlalchemy` only under `app/graph/` (repository);
- `chromadb` only under `app/rag/`;
- vendor SDKs (`openai`, `google.generativeai`, `anthropic`, `ollama`) only under `app/llm/` adapters;
- `app/ui/` imports nothing from `app/` except `schemas` (talks HTTP only);
- adapters instantiated only in `app/api/dependencies.py`.

## 6. CI outline (GitHub Actions, single workflow)

`lint` (ruff + mypy) → `unit+architecture` → `graph+integration` (services: memgraph container) — all required to pass. `e2e` job manual-dispatch only (needs a real key).

## 7. Acceptance criteria (Prompt 11)

1. `make test` green on a clean clone without Docker; `make test-graph` green with the stack up.
2. Validator suites cover 100% of validator branches.
3. Coverage report ≥ 80% (`pytest-cov`), badge-ready.
4. CI workflow file present and self-consistent (paths, markers, services).

---

**End of Document 11. Next: Document 12 (Deployment & Delivery).**

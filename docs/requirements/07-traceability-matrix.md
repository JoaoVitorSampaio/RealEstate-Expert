# Requirements 07 — Traceability Matrix

> The centerpiece of Delivery A. Every row traces: **course requirement (R#) → FR/NFR → kit doc section → implementation phase → verifying test**. No orphan rows: every R1–R8 appears at least once, and every FR/NFR from [`02-functional-requirements.md`](02-functional-requirements.md) / [`03-non-functional-requirements.md`](03-non-functional-requirements.md) appears at least once in Table 2.

## Table 1 — Course requirement → primary coverage

| Course req. (Doc 00 §2) | Primary FR/NFR | Kit doc section | Implementation phase | Verifying test |
|---|---|---|---|---|
| **R1** — Knowledge base as a property graph (Trilha B), Cypher, Memgraph | FR-004, FR-006, FR-020; NFR-009 | Doc 03 §2–6; Doc 04 | phase03, phase04, phase06 | `tests/unit/test_cypher_validator.py`, `tests/graph/test_schema_load.py` |
| **R2** — Graph models knowledge, explicit schema documented | *(satisfied directly by Doc 03 itself — no additional FR invented; the schema tables are the artifact)* | Doc 03 §2–3 | phase03 | manual/report review — schema tables reproduced verbatim (Doc 12 §4) |
| **R3** — Coverage sufficient for demo questions | FR-022 | Doc 01 §6; Doc 03 §8 | phase03, phase05, phase07 | `tests/graph/test_coverage_map.py` |
| **R4** — Reproducible load scripts | FR-020, FR-021; NFR-001, NFR-012, NFR-015 | Doc 03 §6; Doc 04 §5; Doc 05 §4 | phase04, phase05, phase12 | `tests/graph/test_seed_integrity.py`; Doc 12 §6.1 fresh-machine test |
| **R5** — Data sources identified | FR-021 | Doc 05 §2 | phase05 | manual/report review — `data/SOURCES.md` completeness |
| **R6** — System combines KG + LLM + RAG/GraphRAG | FR-001, FR-002, FR-003, FR-007, FR-008, FR-009, FR-011 | Doc 02; Doc 06; Doc 07 | phase06, phase07, phase08, phase09 | `tests/integration/test_ask_flow.py` |
| **R7** — Live demo, grounded answer | FR-012, FR-013, FR-014, FR-025; UC-demo | Doc 09; Doc 10; Doc 12 §3 | phase10, phase11, phase12 | `tests/e2e/test_live_demo_script.py` (manual-dispatch), `docs/demo-roteiro.md` |
| **R8** — Stack respected (LangGraph, Chroma/FAISS, provider-agnostic LLM, consistent embeddings) | NFR-005, NFR-006 | Doc 00 §5; Doc 04 §4 | phase04, phase06, phase08 | `tests/unit/test_config.py` |

## Table 2 — Full FR/NFR coverage (no orphans)

| ID | Primary R | Kit doc section | Phase | Test |
|---|---|---|---|---|
| FR-001 | R6 | Doc 00 §1 | phase07, phase09 | `test_ask_flow.py` |
| FR-002 | R6 | Doc 06 §2.1 | phase07 | `test_intent_parsing.py` |
| FR-003 | R1, R6 | Doc 06 §3 | phase07 | `test_templates.py` |
| FR-004 | R1 | Doc 06 §3.3 | phase06, phase07 | `test_cypher_validator.py` |
| FR-005 | R1 | Doc 06 §3.3 | phase07 | `test_cypher_validator.py` |
| FR-006 | R1, R3 | Doc 06 §4 | phase06, phase07 | `test_repository.py` |
| FR-007 | R6 | Doc 06 §5; Doc 01 §5 | phase07 | `test_ranker.py` |
| FR-008 | R6 | Doc 06 §2; Doc 07 | phase08 | `test_ask_flow.py` |
| FR-009 | R6 | Doc 06 §6 | phase09 | `test_context_builder.py`, `test_conflict_flow.py` |
| FR-010 | R6 | Doc 06 §6 | phase09 | `test_not_found_flow.py` |
| FR-011 | R6, R7 | Doc 08 §1–2 | phase09 | `test_ask_flow.py` |
| FR-012 | R7 | Doc 08 §3 | phase09 | `test_answer_parser.py` |
| FR-013 | R6, R7 | Doc 08 §5 | phase09 | `test_answer_validator.py` |
| FR-014 | R7 | Doc 08 §4 | phase09 | `test_answer_validator.py` |
| FR-015 | R7 | Doc 09 §1, §3 | phase10 | `test_api_errors.py` |
| FR-016 | R4, R7 | Doc 09 §1 | phase10 | Doc 09 acceptance criterion 2 |
| FR-017 | R1 | Doc 09 §1 | phase10 | Doc 09 §1 (schema panel) |
| FR-018 | R4, R5 | Doc 09 §1 | phase10 | Doc 09 acceptance criterion 4 |
| FR-019 | R4 | Doc 09 §1 | phase10 | — (dev convenience, Could) |
| FR-020 | R4 | Doc 03 §6; Doc 05 §4 | phase05 | `test_seed_integrity.py` |
| FR-021 | R5 | Doc 05 §2 | phase05 | manual/report review |
| FR-022 | R3 | Doc 03 §8 | phase03, phase05, phase07 | `test_coverage_map.py`, `test_ask_flow.py` |
| FR-023 | R6 | Doc 05 §5 | phase05, phase07, phase09 | `test_ask_flow.py` |
| FR-024 | R6 | Doc 08 §7.2b | phase09 | adversarial case in `test_ask_flow.py` |
| FR-025 | R7 | Doc 10 | phase11 | e2e / manual demo |
| NFR-001 | R4 | Doc 04 §5 | phase04, phase12 | Doc 12 §6.1 fresh-machine test |
| NFR-002 | R7 | Doc 00 §6.2 | phase09, phase10 | latency assertion in `test_ask_flow.py` |
| NFR-003 | R6, R7 | Doc 06 §7 | phase07, phase09, phase10 | trace fields asserted in `test_ask_flow.py` |
| NFR-004 | R6 | Doc 08 §7.2 | phase09 | `test_answer_validator.py` adversarial cases |
| NFR-005 | R8 | Doc 00 §5; Doc 04 §4 | phase06 | `test_config.py` |
| NFR-006 | R8 | Doc 02 §6; Doc 04 §4 | phase08 | `test_config.py`; README warning (manual) |
| NFR-007 | — (operational) | Doc 04 §6 | phase04 | manual resource check on demo hardware |
| NFR-008 | — (operational) | Doc 02 §6; Doc 04 §4 | phase02, phase04 | `test_config.py`; secret-scan in CI (phase12) |
| NFR-009 | R1 | Doc 11 §5 | phase12 | `test_boundaries.py` |
| NFR-010 | — (architecture) | Doc 09 §2; Doc 11 §5 | phase10, phase12 | `test_boundaries.py` |
| NFR-011 | — (quality gate) | Doc 11 §1, §7 | phase12 | `pytest-cov` report |
| NFR-012 | R4 | Doc 11 §7 | phase12 | CI job definition |
| NFR-013 | R6 | Doc 02 §3.2 | phase09 | code review + `test_boundaries.py` (module separation) |
| NFR-014 | — (quality gate) | Doc 11 §6 | phase12 | CI workflow file |
| NFR-015 | R4 | Doc 04 §6 | phase04 | manual — no `sleep` in compose file (review) |
| NFR-016 | — (i18n) | Doc 01 §2 | phase07, phase09 | `test_answer_validator.py` (language heuristic) |
| NFR-017 | — (availability) | Doc 09 §4 | phase10 | manual load check |

## Coverage check

- All 8 course requirements (R1–R8) appear in Table 1. ✔
- All 25 FRs and all 17 NFRs appear in Table 2. ✔
- Every row names a kit doc section, an implementation phase (`prompts/phase01.json`–`phase12.json`), and a verifying artifact (automated test where one exists per Doc 11; otherwise an explicit manual-review point — never left blank). ✔

# Backlog — Ordered Implementation Sequence

> The single ordered list = the exact order to implement. Following it top-to-bottom guarantees no issue starts before its dependencies (the dependency edges are in [`issues.md`](issues.md)). This is the authoritative sequence; [`sprints.md`](sprints.md) slices it into weeks.

| # | Issue | Epic | Milestone | Depends on |
|---|---|---|---|---|
| 1 | F-01 Directory tree | FOUNDATION | M2 | — |
| 2 | F-02 pyproject.toml | FOUNDATION | M2 | F-01 |
| 3 | F-03 ruff+mypy | FOUNDATION | M2 | F-02 |
| 4 | F-05 gitignore/.env/LICENSE | FOUNDATION | M2 | F-01 |
| 5 | F-06 Settings + test | FOUNDATION | M2 | F-05 |
| 6 | F-07 logging + test | FOUNDATION | M2 | F-06 |
| 7 | F-04 pre-commit | FOUNDATION | M2 | F-03 |
| 8 | F-08 Makefile stubs | FOUNDATION | M2 | F-01 |
| 9 | KG-01 schema.cypher | KG | M3 | M2 |
| 10 | KG-02 constraints.cypher | KG | M3 | KG-01 |
| 11 | KG-03 indexes.cypher | KG | M3 | KG-01 |
| 12 | IN-01 docker-compose | INFRA | M4 | KG-* |
| 13 | IN-02 api.Dockerfile | INFRA | M4 | IN-01 |
| 14 | IN-03 ui.Dockerfile | INFRA | M4 | IN-01 |
| 15 | IN-04 make seed | INFRA | M4 | IN-01, KG-* |
| 16 | DA-07 seed documents | DATA | M5 | — (parallelizable early) |
| 17 | DA-01 node CSVs | DATA | M5 | M4 |
| 18 | DA-02 edge CSVs | DATA | M5 | DA-01 |
| 19 | DA-05 models | DATA | M5 | DA-01 |
| 20 | DA-04 load.cypher | DATA | M5 | DA-02 |
| 21 | DA-06 IngestionService.seed_graph | DATA | M5 | DA-04, DA-05 |
| 22 | DA-03 SOURCES.md | DATA | M5 | DA-01, DA-02 |
| 23 | PO-01 ports | PORTS | M6 | M5 |
| 24 | PO-02 MemgraphRepository | PORTS | M6 | PO-01 |
| 25 | PO-03 SchemaService | PORTS | M6 | PO-02 |
| 26 | PO-04 LLM adapters + factory | PORTS | M6 | PO-01 |
| 27 | PO-05 fakes + contract tests | PORTS | M6 | PO-02, PO-04 |
| 28 | GR-01 intent node | GRAPHRAG | M7 | M6 |
| 29 | GR-02 templates | GRAPHRAG | M7 | GR-01 |
| 30 | GR-03 validator + suite | GRAPHRAG | M7 | PO-03 |
| 31 | GR-05 ranker | GRAPHRAG | M7 | GR-01 |
| 32 | GR-04 cypher_generator | GRAPHRAG | M7 | GR-03 |
| 33 | GR-06 graph_retriever node | GRAPHRAG | M7 | GR-02,03,04,05, PO-02 |
| 34 | RG-01 indexer | RAG | M8 | DA-07, PO-04 |
| 35 | RG-02 ChromaRetriever | RAG | M8 | RG-01 |
| 36 | RG-03 wiring + fake | RAG | M8 | RG-02 |
| 37 | AG-03 system prompt | AGENT | M9 | — (parallelizable) |
| 38 | AG-01 ExpertState | AGENT | M9 | M7, M8 |
| 39 | AG-02 merge_context | AGENT | M9 | AG-01 |
| 40 | AG-04 generation | AGENT | M9 | AG-02, AG-03, PO-04 |
| 41 | AG-05 answer_parser | AGENT | M9 | AG-04 |
| 42 | AG-06 answer_validator | AGENT | M9 | AG-05 |
| 43 | AG-07 workflow + AskService | AGENT | M9 | AG-06, GR-06, RG-02 |
| 44 | AP-01 schemas | API | M10 | M9 |
| 45 | AP-02 composition root | API | M10 | AP-01 |
| 46 | AP-03 routers | API | M10 | AP-02 |
| 47 | AP-04 error handlers + middleware | API | M10 | AP-03 |
| 48 | UI-01 api_client | UI | M11 | M10 |
| 49 | UI-02 main.py UI | UI | M11 | UI-01 |
| 50 | QA-01 boundary tests | QUALITY | M12 | M11 |
| 51 | QA-02 test pyramid | QUALITY | M12 | QA-01 |
| 52 | QA-03 CI | QUALITY | M12 | QA-02 |
| 53 | QA-04 README | QUALITY | M12 | M11 |
| 54 | QA-05 demo script | QUALITY | M12 | M11 |
| 55 | QA-06 coverage + fresh-machine test | QUALITY | M12 | QA-02 |

## Safe parallelism (only where dependencies allow)

- **DA-07 (seed documents)** has no upstream code dependency and can be written any time from M4 onward — pulled early so RG-01 isn't blocked on it later.
- **AG-03 (system prompt)** is verbatim from Doc 08 §2 — it can be committed as soon as anyone picks up M9, independent of the other agent issues.
- **Within EPIC-DATA**, DA-01 and DA-07 are independent; within EPIC-PORTS, PO-04 (LLM adapters) is independent of PO-02/03 (graph) and the two tracks can run in parallel if two people are available.

Everything not called out above is strictly sequential — the numbered order is the safe default when in doubt.

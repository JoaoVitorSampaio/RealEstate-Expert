# Sprints

> 8 weekly sprints mapped onto the roadmap of Doc 00 §8 and milestones M1–M12. Some weeks absorb two phases (the early phases are lighter). Each sprint: goal, issues (from [`backlog.md`](backlog.md)), deliverables, top risk + mitigation (from `docs/requirements/08-risk-analysis.md`), exit criteria. The dependency order makes it impossible to implement anything before its prerequisites.

## Sprint 1 (Week 1) — Understanding + Foundation

- **Goal:** internalize the kit; stand up a clean, typed, linted skeleton.
- **Milestones:** M1, M2.
- **Issues:** phase-01 (tracking issue #2, already closed) · F-01 → F-08.
- **Deliverables:** restatement + ambiguity list (done); directory tree, Poetry project, ruff/mypy/pre-commit, `Settings` + logging with tests.
- **Top risk:** R-11 (secrets discipline) established from day one — mitigation: `.env` gitignored, `.env.example` empty, verified in F-05.
- **Exit criteria:** `ruff`/`mypy`/`pytest`/`pre-commit` all green; tree matches Doc 00 §7 (M2 acceptance).

## Sprint 2 (Week 2) — Knowledge Graph + Docker

- **Goal:** the graph structure exists and the stack boots.
- **Milestones:** M3, M4.
- **Issues:** KG-01 → KG-03 · IN-01 → IN-04.
- **Deliverables:** idempotent schema/constraints/indexes; `docker compose up` healthy; `make seed` applies the cypher.
- **Top risk:** R-06 (Memgraph constraint syntax vs pinned version) — mitigation: pin the image tag in IN-01 and validate KG-02 syntax against it; Doc 03 §4 fallback path ready.
- **Exit criteria:** M3 + M4 acceptance met (cypher idempotent on the pinned image; compose healthy; images build clean).

## Sprint 3 (Week 3) — Data & Ingestion

- **Goal:** a reproducible, validated, populated graph + the RAG document base.
- **Milestone:** M5.
- **Issues:** DA-07 (pulled early) · DA-01 → DA-06 · DA-03.
- **Deliverables:** seed CSVs meeting coverage minimums; `load.cypher` + `seed_graph()` producing identical graphs; SOURCES.md; six seed documents.
- **Top risk:** R-03 (insufficient coverage) — mitigation: the coverage-map test (Doc 03 §8) is a hard gate in DA-06; curate to the minimums before declaring the sprint done. R-09 (dataset consistency) — mitigation: internal-consistency rules enforced in DA-02.
- **Exit criteria:** `make seed` idempotent; coverage-map test green; SOURCES.md complete (M5 acceptance).

## Sprint 4 (Week 4) — Ports, Repository, LLM adapters

- **Goal:** the DIP spine — application code can depend on ports; providers switch by config.
- **Milestone:** M6.
- **Issues:** PO-01 → PO-05.
- **Deliverables:** four Protocols; MemgraphRepository with expansion + paths; SchemaService; four LLM adapters + factory; fakes + contract tests.
- **Top risk:** R-07 (boundary erosion starts here) — mitigation: the import discipline (`neo4j` only in repository, SDKs only in `app/llm/`) is reviewed on every PO-* PR even before `test_boundaries.py` exists (phase 12).
- **Exit criteria:** contract tests green; provider switch verified; paths populated when rows > 0 (M6 acceptance).

## Sprint 5 (Week 5) — GraphRAG pipeline

- **Goal:** a question resolves to validated Cypher, traverses, expands, ranks — safely.
- **Milestone:** M7.
- **Issues:** GR-01 → GR-06.
- **Deliverables:** intent detection; per-intent templates; the 5-check validator with its exhaustive suite; LLM-fallback generator; ranker; graph_retriever node.
- **Top risk:** R-02 (unsafe Cypher) + R-01 (hallucination begins to matter) — mitigation: GR-03's exhaustive validator suite (Doc 11 §2.1) is the gate; adversarial injection cases included before GR-06 is accepted.
- **Exit criteria:** every validator case passes; 7 demo questions resolve via template + meet minimums; single-regeneration policy holds (M7 acceptance).

## Sprint 6 (Week 6) — Document RAG + Agent assembly (start)

- **Goal:** complementary document retrieval, and begin assembling the expert agent.
- **Milestones:** M8, M9 (start).
- **Issues:** RG-01 → RG-03 · AG-03, AG-01, AG-02 (merge_context).
- **Deliverables:** idempotent Chroma indexing; intent-aware retriever with threshold; ExpertState; the merge/context builder with KG-first ordering and conflict rule.
- **Top risk:** R-05 (embedding consistency) — mitigation: RG-01's manifest check aborts on model mismatch (R8). R-04 (LLM availability) — mitigation: fakes let all of this be tested without a live key; Ollama documented for the demo.
- **Exit criteria:** M8 acceptance met (index-docs idempotent, financing retrieval works, manifest test passes); merge_context tests green.

## Sprint 7 (Week 7) — Agent completion + API

- **Goal:** end-to-end grounded answers behind an HTTP API.
- **Milestones:** M9 (finish), M10.
- **Issues:** AG-04 → AG-07 · AP-01 → AP-04.
- **Deliverables:** generation, parser, answer_validator with downgrade-only rubric, ExpertFlow + AskService; the four endpoints with the six error mappings and composition root.
- **Top risk:** R-01 (hallucination) is fully realized here — mitigation: AG-06's answer-validator suite (Doc 11 §2.2) + the adversarial tests (Doc 08 §7.2) gate AG-07; nothing ships until fabricated-citation and injection cases pass.
- **Exit criteria:** golden + not-found + conflict + adversarial tests green (M9); example payloads + all 6 error mappings work (M10).

## Sprint 8 (Week 8) — UI + Quality + Delivery

- **Goal:** demoable, tested, documented, reproducible `v1.0-demo`.
- **Milestones:** M11, M12.
- **Issues:** UI-01, UI-02 · QA-01 → QA-06.
- **Deliverables:** the single-page demo UI; architecture tests; CI; ≥ 80% coverage; full README; the 10-minute demo script; formalized ADRs (already done in bootstrap, re-verified here).
- **Top risk:** R-04 (live-demo LLM outage) — mitigation: QA-05 includes the backup-media note; Ollama offline path documented. R-09 (timeline slip) — mitigation: UI (P2) and QA-04/05 (docs) are the safe things to compress if the week is tight; the P1 functional core is already done by end of Sprint 7.
- **Exit criteria:** `make test`/`test-graph` green; CI self-consistent; README renders; fresh-machine bootstrap (clone→make demo→7 questions) documented; all 12 phases re-verified (M12 acceptance); tag `v1.0-demo`.

## Cadence & ceremonies

- One sprint = one week. Each starts by opening that sprint's issues on GitHub (just-in-time, per `issues.md`) and ends with the phase handoff report(s) from `prompts/_global.json`.
- Risks are re-reviewed at each sprint boundary (`docs/requirements/08-risk-analysis.md` review cadence); a materialized risk is logged and, if it reveals a kit gap, raised as a proposed ADR.
- The dependency order in `backlog.md` is the tie-breaker whenever two issues seem startable — lower number first.

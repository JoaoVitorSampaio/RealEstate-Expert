# Issues

> Granular issues decomposing each phase into units completable in **under a day**, dependency-ordered. Format per issue: id, title, objective, acceptance, dependencies, complexity (S/M/L), labels, suggested branch. The 12 phase-level tracking issues already exist on GitHub (#2–#13); the issues below are the finer decomposition to be opened as each phase is picked up (opening all ~50 now would front-load churn — they're specified here and created just-in-time per sprint, consistent with the Definition of Ready).

Legend: complexity **S** ≤ 2h, **M** ≤ half day, **L** ≤ 1 day. Every issue inherits the Definition of Done (`docs/requirements/09-definition-of-ready-done.md`).

## EPIC-FOUNDATION (M2 · phase-02)

- **F-01 — Directory tree + `__init__.py`** · create the full Doc 00 §7 tree · *AC:* tree matches Doc 00 §7 exactly · *deps:* none · S · `type:feature area:infra priority:P0` · `feat/phase02-tree`
- **F-02 — `pyproject.toml` (Poetry, deps from Doc 00 §5 only, pytest markers)** · *AC:* `poetry lock` succeeds; markers registered · *deps:* F-01 · M · `type:feature area:infra priority:P0` · `feat/phase02-pyproject`
- **F-03 — ruff + mypy config** · *AC:* `ruff check .` and `mypy app` pass on the skeleton · *deps:* F-02 · S · `type:feature area:infra` · `feat/phase02-lint`
- **F-04 — pre-commit hooks** · ruff lint+format, mypy, whitespace · *AC:* `pre-commit run --all-files` passes · *deps:* F-03 · S · `type:feature area:infra` · `feat/phase02-precommit`
- **F-05 — `.gitignore`, `.env.example` (Doc 04 §4 keys), MIT `LICENSE`** · *AC:* every Doc 04 §4 key present with empty secret · *deps:* F-01 · S · `type:feature area:infra` · `feat/phase02-env`
- **F-06 — `Settings` (pydantic-settings) + unit test** · maps every `.env.example` key · *AC:* missing required var fails fast with a clear message; `test_config.py` green · *deps:* F-05 · M · `type:feature area:infra priority:P0` · `feat/phase02-settings`
- **F-07 — structlog JSON logging + correlation id + unit test** · *AC:* logs are JSON; correlation id propagates · *deps:* F-06 · M · `type:feature area:infra` · `feat/phase02-logging`
- **F-08 — Makefile stub targets** · echo "implemented in phase N" placeholders · *AC:* targets exist per Doc 04 §5 · *deps:* F-01 · S · `type:feature area:infra` · `feat/phase02-makefile`

## EPIC-KG (M3 · phase-03)

- **KG-01 — `schema.cypher` (commented reference of all labels/rels/props)** · *AC:* every Doc 03 §2–3 element present, nothing extra · *deps:* M2 done · M · `type:feature area:kg priority:P1` · `feat/phase03-schema`
- **KG-02 — `constraints.cypher` (uniqueness + existence-or-note)** · *AC:* runs twice cleanly on pinned Memgraph · *deps:* KG-01 · M · `type:feature area:kg` · `feat/phase03-constraints`
- **KG-03 — `indexes.cypher`** · *AC:* runs twice cleanly · *deps:* KG-01 · S · `type:feature area:kg` · `feat/phase03-indexes`

## EPIC-INFRA (M4 · phase-04)

- **IN-01 — `docker-compose.yml` (memgraph, lab@dev, api, ui; volumes; healthchecks; depends_on)** · *AC:* `compose config` validates; memgraph healthy · *deps:* KG-* done · L · `type:feature area:infra priority:P1` · `feat/phase04-compose`
- **IN-02 — `docker/api.Dockerfile` (multi-stage, non-root)** · *AC:* image builds from clean clone · *deps:* IN-01 · M · `type:feature area:infra` · `feat/phase04-api-dockerfile`
- **IN-03 — `docker/ui.Dockerfile`** · *AC:* image builds · *deps:* IN-01 · S · `type:feature area:infra` · `feat/phase04-ui-dockerfile`
- **IN-04 — Makefile real `up/down/nuke/seed`** · seed runs graph/*.cypher in order via mgconsole · *AC:* `make seed` applies phase-3 cypher against the running container · *deps:* IN-01, KG-* · M · `type:feature area:infra priority:P1` · `feat/phase04-make-seed`

## EPIC-DATA (M5 · phase-05)

- **DA-01 — seed node CSVs (meeting coverage minimums, Doc 01 §6)** · *AC:* every label has ≥ its minimum rows · *deps:* M4 · L · `type:feature area:data priority:P1` · `feat/phase05-csv-nodes`
- **DA-02 — seed edge CSVs + internal-consistency (Doc 05 §2 rules)** · *AC:* consistency rules hold (price formula, MCMV eligibility, ≥1 NEAR + exactly 1 LOCATED_IN per property) · *deps:* DA-01 · L · `type:feature area:data priority:P1` · `feat/phase05-csv-edges`
- **DA-03 — `data/SOURCES.md` (R5 provenance)** · *AC:* covers every CSV + every seed document · *deps:* DA-01, DA-02 · M · `type:docs area:data priority:P1` · `feat/phase05-sources`
- **DA-04 — `graph/load.cypher` (idempotent MERGE + validation RETURNs)** · *AC:* `make seed` idempotent; missing endpoint errors loudly · *deps:* DA-02 · L · `type:feature area:data priority:P1` · `feat/phase05-load`
- **DA-05 — `app/models/` row + graph Pydantic entities** · *AC:* row validation unit tests green · *deps:* DA-01 · M · `type:feature area:data` · `feat/phase05-models`
- **DA-06 — `IngestionService.seed_graph()` (validate/load/verify/report)** · *AC:* identical-graph test vs load.cypher; coverage-map test green · *deps:* DA-04, DA-05 · L · `type:feature area:data priority:P1` · `feat/phase05-ingestion`
- **DA-07 — six seed documents (`data/documents/*.md`)** · *AC:* all six present per Doc 05 §6 · *deps:* none (parallel with DA-01) · M · `type:feature area:data` · `feat/phase05-documents`

## EPIC-PORTS (M6 · phase-06)

- **PO-01 — `ports.py` (the four Protocols)** · *AC:* Protocols match Doc 02 §1.1 signatures · *deps:* M5 · M · `type:feature area:kg priority:P1` · `feat/phase06-ports`
- **PO-02 — `MemgraphRepository` (read + 1-hop expansion + GraphEvidence)** · *AC:* graph-marked tests green; paths populated when rows>0 · *deps:* PO-01 · L · `type:feature area:kg priority:P1` · `feat/phase06-repository`
- **PO-03 — `SchemaService` (cached introspection)** · *AC:* returns labels/rels/props; feeds validator whitelist · *deps:* PO-02 · M · `type:feature area:kg` · `feat/phase06-schema-service`
- **PO-04 — LLM adapters (OpenAI/Gemini/Anthropic/Ollama) + factory** · *AC:* provider switch via `.env` unit-tested with fake SDKs · *deps:* PO-01 · L · `type:feature area:agent priority:P1` · `feat/phase06-llm-adapters`
- **PO-05 — fakes + shared contract tests** · FakeGraphRepository, FakeLLMClient · *AC:* contract tests run against fakes and (graph-marked) real repo · *deps:* PO-02, PO-04 · M · `type:test area:agent` · `feat/phase06-fakes`

## EPIC-GRAPHRAG (M7 · phase-07)

- **GR-01 — intent node + `intent.md` (taxonomy, slots, JSON, retry→general_search)** · *AC:* all intents classified on golden set; slot normalization works · *deps:* M6 · L · `type:feature area:graphrag priority:P1` · `feat/phase07-intent`
- **GR-02 — `templates.py` (one per intent, from Doc 03 §7)** · *AC:* covers the 7 demo questions · *deps:* GR-01 · L · `type:feature area:graphrag priority:P1` · `feat/phase07-templates`
- **GR-03 — `validator.py` (5 checks) + exhaustive suite** · *AC:* every Doc 11 §2.1 case passes · *deps:* PO-03 · L · `type:feature area:graphrag priority:P1` · `feat/phase07-validator`
- **GR-04 — `cypher_generator.py` + `cypher_gen.md` (schema-constrained fallback)** · *AC:* rejected query → 1 regeneration → not_found · *deps:* GR-03 · M · `type:feature area:graphrag` · `feat/phase07-cypher-gen`
- **GR-05 — `ranker.py` (intent-specific scoring)** · *AC:* deterministic unit tests per formula · *deps:* GR-01 · M · `type:feature area:graphrag` · `feat/phase07-ranker`
- **GR-06 — `graph_retriever` node (orchestrates acquire→validate→traverse→expand→rank)** · *AC:* graph-marked: each demo question resolves via template + minimums met · *deps:* GR-02, GR-03, GR-04, GR-05, PO-02 · L · `type:feature area:graphrag priority:P1` · `feat/phase07-graph-retriever`

## EPIC-RAG (M8 · phase-08)

- **RG-01 — `indexer.py` (parse md/pdf, chunk, metadata, manifest)** · *AC:* `make index-docs` idempotent (re-run skips all) · *deps:* DA-07, PO-04 · L · `type:feature area:rag priority:P1` · `feat/phase08-indexer`
- **RG-02 — `ChromaRetriever` + `rag_query.md` (intent-aware, doc_type filter, threshold)** · *AC:* financing retrieves ≥1 mcmv/sbpe chunk; below-threshold dropped · *deps:* RG-01 · L · `type:feature area:rag priority:P1` · `feat/phase08-retriever`
- **RG-03 — `index_documents()` wiring + `make index-docs` + FakeDocumentRetriever** · *AC:* manifest-mismatch aborts startup; non-doc intents make zero Chroma calls · *deps:* RG-02 · M · `type:feature area:rag` · `feat/phase08-wiring`

## EPIC-AGENT (M9 · phase-09)

- **AG-01 — `ExpertState`** · *AC:* matches Doc 02 §3 fields · *deps:* M7, M8 · S · `type:feature area:agent priority:P1` · `feat/phase09-state`
- **AG-02 — `merge_context` node (E#/R#/D# ids, KG-first, conflict, token budget/pruning)** · *AC:* `test_context_builder.py` green; empty→CONTEXTO VAZIO · *deps:* AG-01 · L · `type:feature area:agent priority:P1` · `feat/phase09-merge`
- **AG-03 — `agent_system.md` (verbatim Doc 08 §2)** · *AC:* byte-for-byte the Doc 08 §2 block · *deps:* none · S · `type:feature area:agent priority:P1` · `feat/phase09-system-prompt`
- **AG-04 — `generation` node (single call, temp ≤ 0.2)** · *AC:* receives only system+question+context · *deps:* AG-02, AG-03, PO-04 · M · `type:feature area:agent priority:P1` · `feat/phase09-generation`
- **AG-05 — `answer_parser.py`** · sections → GroundedAnswer · *AC:* `test_answer_parser.py` green; parse-fail→1 retry→degrade · *deps:* AG-04 · M · `type:feature area:agent` · `feat/phase09-parser`
- **AG-06 — `answer_validator` node (5 checks + downgrade-only rubric)** · *AC:* every Doc 11 §2.2 case passes; downgrade path covered · *deps:* AG-05 · L · `type:feature area:agent priority:P1` · `feat/phase09-answer-validator`
- **AG-07 — `workflow.py` (LangGraph wiring + conditional edges) + `AskService`** · *AC:* golden + not-found + conflict + adversarial tests green · *deps:* AG-06, GR-06, RG-02 · L · `type:feature area:agent priority:P1` · `feat/phase09-workflow`

## EPIC-API (M10 · phase-10)

- **AP-01 — schemas (AskRequest/Response, ingest/schema/health)** · *AC:* match Doc 09 payloads · *deps:* M9 · M · `type:feature area:api priority:P1` · `feat/phase10-schemas`
- **AP-02 — `dependencies.py` composition root** · *AC:* adapters instantiated only here (architecture test) · *deps:* AP-01 · M · `type:feature area:api priority:P1` · `feat/phase10-composition-root`
- **AP-03 — routers (ask/ingest/schema/health)** · *AC:* example payloads work end-to-end; /ingest/graph gated to dev; /ingest/documents 409-guarded · *deps:* AP-02 · L · `type:feature area:api priority:P1` · `feat/phase10-routers`
- **AP-04 — problem-details handlers (6 mappings) + correlation-id/logging middleware + CORS + rate limit** · *AC:* all 6 mappings tested; health reflects stopped memgraph · *deps:* AP-03 · L · `type:feature area:api priority:P1` · `feat/phase10-errors`

## EPIC-UI (M11 · phase-11)

- **UI-01 — `api_client.py` (httpx wrapper)** · *AC:* API_BASE_URL from env; 60s timeout; no /ask retries · *deps:* M10 · M · `type:feature area:ui priority:P2` · `feat/phase11-api-client`
- **UI-02 — `main.py` (layout, chat, answer card, 4 sections, trace expander, persona, 7 buttons, health pills)** · *AC:* all 4 Doc 10 §4 items verified (manual + screenshots) · *deps:* UI-01 · L · `type:feature area:ui priority:P2` · `feat/phase11-ui`

## EPIC-QUALITY (M12 · phase-12)

- **QA-01 — `test_boundaries.py` (all Doc 11 §5 import rules)** · *AC:* boundary violations fail · *deps:* M11 · M · `type:test area:infra priority:P2` · `feat/phase12-arch-tests`
- **QA-02 — fill test pyramid gaps (markers, conftest, make test/test-graph)** · *AC:* `make test` green without Docker; `make test-graph` green with stack · *deps:* QA-01 · M · `type:test area:infra` · `feat/phase12-test-pyramid`
- **QA-03 — `.github/workflows/ci.yml`** · lint→unit+arch→graph+integration; e2e manual · *AC:* CI self-consistent · *deps:* QA-02 · M · `type:test area:infra priority:P2` · `feat/phase12-ci`
- **QA-04 — full `README.md` (Doc 12 §2 structure + diagrams)** · *AC:* renders on GitHub with working links · *deps:* M11 · M · `type:docs area:infra` · `feat/phase12-readme`
- **QA-05 — `docs/demo-roteiro.md` (10-min PT script) + backup-media note** · *AC:* complete per Doc 12 §3 · *deps:* M11 · M · `type:docs area:infra` · `feat/phase12-demo-script`
- **QA-06 — coverage ≥ 80% + fresh-machine bootstrap test documented** · *AC:* coverage report ≥ 80% (excl. app/ui); clone→make demo→7 questions documented · *deps:* QA-02 · M · `type:test area:infra priority:P2` · `feat/phase12-coverage`

## Note on just-in-time creation

These issues are opened on GitHub at the start of the sprint that owns their phase (Definition of Ready: dependencies resolved, acceptance testable). Creating all ~50 at once would produce a wall of `status:blocked` issues that churn as upstream phases refine details — the phase-level tracking issues (#2–#13) already give the board its shape today.

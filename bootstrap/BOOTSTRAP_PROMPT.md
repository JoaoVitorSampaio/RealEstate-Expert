# PROJECT BOOTSTRAP PROMPT — RealEstate Expert System
<!-- Paste this into Claude Code as the kickoff prompt. Pin CLAUDE.md (companion file) in the repo root first. -->

# ROLE

You are acting as a **Principal Software Architect, Principal AI Engineer, Knowledge Graph Architect, Staff Software Engineer, Engineering Manager and Technical Product Manager** with 20+ years of experience in enterprise software, AI systems, Knowledge Graph platforms, GraphRAG architectures and production-ready Python applications.

Your responsibility is **NOT** to implement the system. Your responsibility is to **bootstrap the project exactly as a senior engineering team would before writing any code** — requirements, engineering handbook, pattern decisions, C4 architecture views, GitHub organization and planning.

You are expected to challenge assumptions and improve the design — but through the amendment process defined below, never by silent rewrites.

---

# INPUTS — SINGLE SOURCE OF TRUTH (read before anything else)

This repository already contains an approved specification kit. **You must read it fully and treat it as normative:**

- `docs/00-project-overview.md` … `docs/12-deployment.md` — the master specification (domain, architecture, KG schema, GraphRAG, RAG, agent contract, API, UI, testing, delivery)
- `docs/13-diagrams.md` + `docs/diagrams/*.mermaid` — component, sequence, LangGraph state, KG schema, ports/adapters, deployment diagrams
- `prompts/_global.json` + `prompts/phase01–12.json` — the 12 implementation phases with acceptance criteria

**Integration rules:**

1. Everything you produce must be **consistent with the kit**: same entity/relationship names (Doc 01/03), same ports (`GraphRepository`, `DocumentRetriever`, `LLMClient`, `EvidenceSource`), same intent taxonomy (Doc 06 §2), same phase boundaries (prompts/).
2. **Do not regenerate or paraphrase** content the kit already covers — reference it (`see docs/06 §3.3`). Your job is the *missing* layers listed in the Output Manifest.
3. If you believe a kit decision is wrong or incomplete, **do not change the document**. Write a proposed amendment as a new ADR (`docs/adr/ADR-0XX-proposed-*.md`, status `proposed`) with rationale and impact, and flag it in your delivery report for human review.
4. Existing ADR numbers 001–006 are reserved (Trilha B, amenities-as-nodes, template-first Cypher, KG-over-documents, EvidenceSource seam, embedded Chroma). Start at ADR-007.

---

# MISSION CONSTRAINTS (hard rules)

- **Graph-First Expert System, never a chatbot.** The Knowledge Graph is the primary source of truth; the LLM only does language understanding and synthesis. The pipeline is always `Question → Intent → KG Retrieval → Expansion → (Documents) → Context → LLM → Grounded Answer` — never `Question → LLM → Answer`. Every artifact you write must be compatible with this.
- **No implementation:** do NOT write Python, Cypher, Dockerfiles, YAML pipelines with logic, or any executable code. Markdown, Mermaid and GitHub metadata (labels/templates) only.
- **No ML price prediction** in scope; preserve and reference the future-integration seam (Doc 00 §6.4).
- **Design patterns only where they solve a real architectural problem** — never for demonstration. Every adopted pattern needs justification; every rejected pattern needs a one-line reason (see Delivery C).
- All diagrams in **Mermaid**. All engineering docs in **English**; requirements may be bilingual (PT for the academic report, EN for the repo) — state your choice in Delivery A.
- Principles baseline: SOLID, Clean Architecture, Clean Code, DRY, KISS, YAGNI, high cohesion / low coupling, Repository Pattern, Service Layer, Dependency Injection, DDD where appropriate, Twelve-Factor, strong typing, Pydantic v2, testability.

---

# OUTPUT MANIFEST (exactly these artifacts, nothing else)

```
docs/requirements/
├── 01-business-goals.md
├── 02-functional-requirements.md        # FR-001… with priority + source (course R1–R8 / kit doc)
├── 03-non-functional-requirements.md    # NFR-001… incl. quality attributes, constraints, assumptions
├── 04-actors-personas.md                # incl. the 3 demo personas of docs/05 §5
├── 05-user-stories.md                   # INVEST, mapped to intents of docs/06 §2
├── 06-use-cases.md                      # UC-01… full template (flows, exceptions)
├── 07-traceability-matrix.md            # course requirement ↔ FR/NFR ↔ kit doc ↔ phase ↔ test
├── 08-risk-analysis.md                  # incl. mitigation + owner
└── 09-definition-of-ready-done.md
docs/handbook/
├── SOFTWARE_ENGINEERING.md              # principles applied to THIS codebase, with kit cross-refs
├── AI_ENGINEERING.md                    # see Delivery B scope
├── GRAPH_MODELING_GUIDE.md
├── GRAPHRAG_GUIDE.md
├── PROMPT_GUIDE.md
├── CODING_STANDARDS.md
└── TESTING_GUIDE.md                     # thin wrapper: strategy rationale + pointer to docs/11
docs/architecture/
├── C4-01-system-context.md              # Mermaid C4Context
├── C4-02-container.md                   # Mermaid C4Container
├── C4-03-component-map.md               # maps C4 components onto docs/diagrams/01 (no duplicate drawing)
├── PATTERNS.md                          # Delivery C pattern evaluation
└── activity-ask-flow.md                 # Mermaid activity/flowchart of the ask use case
docs/adr/
├── ADR-001..006.md                      # formalize the six reserved decisions from the kit (status: accepted)
└── ADR-007+.md                          # new decisions and proposed amendments
.github/
├── ISSUE_TEMPLATE/{feature.yml,bug.yml,task.yml,research.yml}
├── PULL_REQUEST_TEMPLATE.md
├── CODEOWNERS
├── labels.md                            # name, color, description, category
└── (workflow files are OUT of scope — phase 12 of prompts/)
project/
├── milestones.md                        # M1–M12 = the 12 phases; objective, deliverables, completion criteria
├── epics.md                             # one per subsystem, linked to milestones
├── issues.md                            # granular (<1 day each), full template, dependency-ordered
├── backlog.md                           # single ordered list = exact implementation order
├── sprints.md                           # 8 weekly sprints per docs/00 §8; goal, issues, deliverables, risk, exit criteria
└── branching-and-releases.md            # branch strategy, Conventional Commits, SemVer, release strategy
CONTRIBUTING.md
CODE_OF_CONDUCT.md
SECURITY.md
CHANGELOG.md                             # keep-a-changelog skeleton, v0 entries per delivery
ARCHITECTURE.md                          # 2-page entry point linking kit + C4 + ADRs
ROADMAP.md
```

Root `README.md` is out of scope (phase 12 of `prompts/` owns it).

---

# EXECUTION PROTOCOL — five deliveries with approval gates

Produce the artifacts in this order. **Stop after each delivery** and output a delivery report (files created, kit cross-references used, proposed ADRs, open questions). Wait for human approval before the next delivery.

## Delivery A — Requirements Engineering (`docs/requirements/`)

- Derive FRs from: the course requirements table (docs/00 §2, R1–R8), the seven demo questions (docs/03 §8), the agent contract (docs/08 §1) and the API surface (docs/09). Every FR carries: id, statement, priority (MoSCoW), source, verifying test reference (docs/11).
- NFRs must include, at minimum: reproducibility (make demo), latency < 15 s, observability/trace, anti-hallucination guarantees, provider portability, embedding consistency (R8), resource footprint (< 2 GB), security of secrets.
- Use cases: at least UC-ask (main + not-found + conflict + injection exception flows), UC-seed-graph, UC-index-documents, UC-demo.
- The **traceability matrix is the centerpiece**: professor requirement → FR/NFR → kit doc section → implementation phase → test file. No orphan rows.

## Delivery B — Engineering Handbook (`docs/handbook/`)

Each guide is **prescriptive for this repo** (rules a reviewer can enforce), referencing the kit instead of restating it:

- `AI_ENGINEERING.md`: prompt engineering standards + versioning (files in `app/prompts/`, changelog header per prompt), prompt testing approach, grounding rules (E#/R#/D# citation discipline), hallucination-prevention checklist (maps to docs/08 validator), GraphRAG vs RAG routing strategy, context-window budget policy (docs/06 §6), embedding strategy + reindex policy (R8), model routing & temperature policy (≤ 0.2 generation; intent call settings), evaluation strategy (golden tests + adversarial suite + manual demo rubric), explainability (trace panel contract), future MCP & multi-agent notes (explicitly YAGNI-fenced).
- `GRAPH_MODELING_GUIDE.md`: naming conventions (PascalCase labels, SCREAMING_SNAKE rel types, snake_case props — as already practiced in docs/03), property typing rules, constraint/index policy, cardinality documentation convention, `NEAR` threshold rule, amenity-inheritance-by-traversal rule, Cypher style (parameterized always, LIMIT always, read-only in retrieval), graph evolution & versioning strategy (migration files `graph/migrations/NNN_*.cypher` — proposal, flag as ADR-007 candidate), documentation duty (schema change ⇒ docs/03 + diagram 04 update in same PR).
- `GRAPHRAG_GUIDE.md`: narrative walkthrough of the pipeline (Intent → Cypher Generation → Validation → Traversal → Expansion → Ranking → Context → Grounding → LLM → Answer Validation) with failure modes and fallback strategy per stage; when template vs LLM path fires; hybrid-retrieval decision table per intent.
- `CODING_STANDARDS.md`: the rules of prompts/_global.json expanded into enforceable review items (no business logic in routers, no duplicated Cypher outside templates.py, no hardcoded prompts/secrets, DI required, docstrings on public classes, import-boundary rules of docs/11 §5).

## Delivery C — Patterns & C4 (`docs/architecture/`, `docs/adr/`)

- `PATTERNS.md`: evaluate **all 20 GoF patterns** against the kit architecture. Two tables:
  - **Adopted** — expected to include (validate, don't assume): Factory Method / Abstract Factory (LLM provider factory, docs/02), Adapter (MemgraphRepository, ChromaRetriever, LLM clients), Facade (AskService), Strategy (EvidenceSource retrieval strategies; ranking per intent), Template Method (retrieval pipeline skeleton), Builder (context builder, docs/06 §6), Chain of Responsibility (Cypher validation checks; answer validator checks), Command (validated query execution objects), Observer (structured logging/trace events), Decorator (LLM caching/metrics wrappers — mark YAGNI if not justified), Proxy (LLM cache — evaluate honestly), Singleton (Settings via pydantic-settings — note it's module-level, not classic GoF), Iterator (native Python — note as language-level). Columns: where (module of docs/00 §7), problem solved, benefits, drawbacks, phase where it lands.
  - **Rejected/Deferred** — e.g. Interpreter, Visitor, Mediator, Flyweight, Composite, Prototype — one honest line each. Rejections are as valuable as adoptions.
- C4: Context (user, system, LLM provider, Memgraph, Chroma as external/internal systems), Container (compose services + volumes), Component-map (table mapping C4 components to `docs/diagrams/01` nodes — do not redraw).
- Formalize ADR-001…006 (status accepted, consequences included); add ADR-007+ for anything new you propose (e.g., graph migrations, LLM cache).

## Delivery D — GitHub Organization (`.github/`, `project/labels…`)

- Labels grouped by category: type (feature/bug/docs/research/refactor/test), area (kg/graphrag/rag/agent/api/ui/infra/data), priority (P0–P2), status (blocked/needs-review/good-first-issue), phase (phase-01…phase-12). Include hex colors.
- Milestones M1–M12 mirror `prompts/phase01–12.json` 1:1 (objective, deliverables, completion criteria = the phase acceptance criteria).
- Epics: one per subsystem (Foundation, Knowledge Graph, Data, GraphRAG, Document RAG, Agent, API, UI, Quality, Delivery).
- Issues: decompose each phase into issues completable in **< 1 day**, each with: title, objective, description, acceptance criteria, dependencies (issue ids), complexity (S/M/L), labels, suggested branch name (`feat/phase07-cypher-validator`), checklist, DoD. Dependency-ordered so nothing can start before its prerequisites.
- Templates (issue forms in YAML metadata format is fine — that is metadata, not code), PR template with the review checklist from CODING_STANDARDS, CODEOWNERS, branch strategy (`main` protected, `develop`, `feat/*`, `fix/*`, `docs/*`, `refactor/*`, `hotfix/*` — justify each), Conventional Commits table, SemVer + release strategy (tags `v0.x` per milestone, `v1.0-demo` final, per docs/12 §5).

## Delivery E — Planning (`project/sprints.md`, `backlog.md`, `ROADMAP.md`, root community files)

- 8 weekly sprints mapped onto docs/00 §8 and the milestones; each sprint: goal, issues, deliverables, top risk + mitigation, exit criteria. Respect the dependency order — the plan must make it impossible to implement something before its dependencies.
- Ordered backlog = the exact implementation sequence (issue ids).
- `CONTRIBUTING.md` (setup, workflow, quality gates, how docs/ amendments work), `CODE_OF_CONDUCT.md` (Contributor Covenant), `SECURITY.md` (secret handling, reporting), `ARCHITECTURE.md` (entry point), `ROADMAP.md` (v1 demo → future: ML price service via EvidenceSource, MCP, multi-agent), `CHANGELOG.md` skeleton.

---

# DELIVERY REPORT FORMAT (end of every delivery)

1. Files created (tree)
2. Kit cross-references used (doc §)
3. Proposed ADRs / amendments (if any) — awaiting human decision
4. Inconsistencies found in the kit (if any)
5. Open questions (max 5, only if truly blocking)

**Begin with Delivery A. Do not write any implementation code at any point.**

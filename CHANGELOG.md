# Changelog

All notable changes to this project are documented here. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project adheres to [Semantic Versioning](https://semver.org/). Commit conventions: [Conventional Commits](https://www.conventionalcommits.org/) (see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`project/branching-and-releases.md`](project/branching-and-releases.md)).

## [Unreleased]

### Added
- **Specification kit** (`docs/00`–`docs/13`): the master specification — domain, architecture, Knowledge Graph schema, GraphRAG/RAG pipelines, agent contract, API, frontend, testing, deployment, and the official Mermaid diagrams.
- **Phase prompts** (`prompts/_global.json`, `prompts/phase01`–`phase12.json`): the 12 ordered implementation phases with acceptance criteria.
- **Bootstrap — Delivery A (Requirements):** `docs/requirements/` — business goals, functional/non-functional requirements, actors & personas, user stories, use cases, the R1–R8 traceability matrix, risk analysis, Definition of Ready/Done.
- **Bootstrap — Delivery B (Engineering Handbook):** `docs/handbook/` — SOFTWARE_ENGINEERING, CODING_STANDARDS, AI_ENGINEERING, PROMPT_GUIDE, GRAPH_MODELING_GUIDE, GRAPHRAG_GUIDE, TESTING_GUIDE.
- **Bootstrap — Delivery C (Architecture & ADRs):** `docs/architecture/` (C4 context/container/component-map, PATTERNS, ask-flow activity) and `docs/adr/` (ADR-001–006 formalized as Accepted, ADR-007 graph migrations Proposed, ADR-008 doc-language Accepted).
- **Bootstrap — Delivery D (GitHub Organization):** `.github/` issue forms (feature/bug/task/research), PR template, CODEOWNERS, labels reference; repository labels and milestones M1–M12 created.
- **Bootstrap — Delivery E (Planning & Community):** `project/` (milestones, epics, issues, backlog, sprints, branching-and-releases) and root community files (`ARCHITECTURE.md`, `ROADMAP.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, this changelog).
- `CONTRIBUTING.md` (branch strategy, Conventional Commits, Clean Code, AI-agent guidance) — retained from prior repository practice.
- Root `README.md` placeholder (the full README is produced in phase 12, Doc 12 §2).

### Notes
- **No application code exists yet.** This is the documentation/planning foundation; implementation begins at milestone M2 (`prompts/phase02.json`). See [`ROADMAP.md`](ROADMAP.md).

---

## Versioning convention

- Pre-1.0: tags `v0.x`, one per completed milestone (Doc 12 §5); API/schema may change between minor versions (SemVer pre-stable).
- Final delivery: `v1.0-demo`.
- The Knowledge Graph schema (`schema_vN`) and prompts (per-file versions) version independently of the software — see [`project/branching-and-releases.md`](project/branching-and-releases.md).

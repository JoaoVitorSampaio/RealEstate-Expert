# GitHub Labels

> The label taxonomy for this repository, grouped by category. These labels are already created on the GitHub repo (via `gh label create`); this file is the human-readable reference and the source of truth if labels ever need re-creating. Every issue carries at least one `type:*`, one `area:*` (where applicable), one `priority:*`, and its `phase:*`.

## type — what kind of work

| Label | Hex | Meaning |
|---|---|---|
| `type:feature` | `#0E8A16` | New capability or implementation work |
| `type:bug` | `#D73A4A` | Something isn't working as specified |
| `type:docs` | `#0075CA` | Documentation only |
| `type:research` | `#5319E7` | Understanding/analysis, no code produced |
| `type:refactor` | `#FBCA04` | Internal change, no external behavior change |
| `type:test` | `#C5DEF5` | Test-only change |

## area — which subsystem

| Label | Hex | Meaning |
|---|---|---|
| `area:kg` | `#1D76DB` | Knowledge Graph schema/repository |
| `area:graphrag` | `#0052CC` | GraphRAG pipeline (intent, cypher, validation, ranking) |
| `area:rag` | `#006B75` | Document RAG (chunking, embeddings, retrieval) |
| `area:agent` | `#5319E7` | LangGraph agent, generation, answer validation |
| `area:api` | `#0E8A16` | FastAPI HTTP layer |
| `area:ui` | `#E99695` | Streamlit UI |
| `area:infra` | `#BFD4F2` | Docker, tooling, CI, config |
| `area:data` | `#FEF2C0` | Seed datasets, ingestion, provenance |

## priority

| Label | Hex | Meaning |
|---|---|---|
| `priority:P0` | `#B60205` | Blocking — nothing downstream can proceed |
| `priority:P1` | `#D93F0B` | Core functionality for the graded demo |
| `priority:P2` | `#FBCA04` | Important but not blocking core delivery |

## status

| Label | Hex | Meaning |
|---|---|---|
| `status:blocked` | `#000000` | Waiting on a dependency (see issue body) |
| `status:needs-review` | `#FBCA04` | Awaiting human/PR review |
| `status:good-first-issue` | `#7057FF` | Good entry point for a new contributor |

## phase — implementation phase (1:1 with `prompts/phaseNN.json` and milestones M1–M12)

`phase:phase-01` … `phase:phase-12`, all `#C2E0C6`. Each maps to the milestone of the same number.

## Conventions

- A `type:*` label is mandatory on every issue.
- An `area:*` label is mandatory on any issue touching code (a pure-research or process issue may omit it).
- A `priority:*` label is mandatory on any issue attached to a milestone.
- The `phase:*` label mirrors the milestone; keep them consistent.

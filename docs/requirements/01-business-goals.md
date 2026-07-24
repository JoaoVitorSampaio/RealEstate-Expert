# Requirements 01 — Business Goals

> Language note (Delivery A choice, per BOOTSTRAP_PROMPT.md "Mission Constraints"): all requirements documents in this `docs/requirements/` set are written in **English**, consistent with "all engineering docs in English." Canonical user-facing artifacts quoted verbatim (demo questions, system prompt, not-found phrasing) are kept in **Portuguese**, per the ubiquitous-language rule (Doc 01 §2: UI/answers in PT, code/docs in EN). The academic report itself (out of scope for this repo deliverable) may be written in PT per Doc 12 §2.

## 1. Why this project exists

RealEstate Expert is an Expert Systems course deliverable (UFPB) whose grading criteria (Doc 00 §2, R1–R8) require a **Knowledge-Graph-grounded** expert system — not a chatbot, not a relational filter. The business goals below exist to keep every subsequent artifact (requirements, handbook, architecture, planning) anchored to what actually gets graded and to the Graph-First mission constraint (Doc 00 §1, Doc 02 §1).

## 2. Goals

| ID | Goal | Success signal | Kit source |
|---|---|---|---|
| **BG-01** | Demonstrate a Graph-First expert system where the LLM never originates facts — only understands and synthesizes | 0 fabricated citations across the adversarial test suite (Doc 08 §7.2c); anti-hallucination contract (Doc 00 §6.3, Doc 08 §1) holds on all 7 demo questions | Doc 00 §1, §6.3; Doc 08 |
| **BG-02** | Satisfy every course evaluation criterion R1–R8 verifiably in the repository | Traceability matrix (`07-traceability-matrix.md`) shows no orphan row against R1–R8 | Doc 00 §2 |
| **BG-03** | Deliver multi-hop reasoning + explainability that a relational filter cannot provide | Every `GroundedAnswer` cites ≥ 1 entity and ≥ 1 relationship when evidence exists (Doc 08 §5.2) and exposes `graph_paths` | Doc 00 §1.1, Doc 08 §3 |
| **BG-04** | Be reproducible by any grader from a clean clone with one command | `git clone && cp .env.example .env && make demo` yields a working system (Doc 04 §5, Doc 12 §6.1) | R4; Doc 04, Doc 12 |
| **BG-05** | Be live-demonstrable in Portuguese within a 10-minute script covering all 7 question families plus an adversarial case | `docs/demo-roteiro.md` (Doc 12 §3) executes end-to-end within the 15 s per-question latency budget (Doc 00 §6.2) | R7; Doc 12 §3 |
| **BG-06** | Keep a clean seam for a future ML price-estimation service without core refactoring | `EvidenceSource` port documented and unimplemented-but-ready (Doc 00 §6.4, Doc 02 §1.1) | Doc 00 §6.4 |

## 3. Non-goals (explicitly out of scope for v1)

Per Doc 00 §4.2:

- Price prediction via Machine Learning (future integration only, via `EvidenceSource`/`PriceModelSource`).
- User authentication, multi-tenancy, production hardening.
- Real scraped listings — the dataset is curated/fictional with identified provenance (`data/SOURCES.md`, R5).
- Write operations on the graph from the chat interface (the `/ask` path is read-only, Doc 03 §9).

## 4. Relationship to the academic grading criteria

Every goal above traces to at least one of R1–R8 (Doc 00 §2). The full requirement-by-requirement mapping is centralized in [`07-traceability-matrix.md`](07-traceability-matrix.md) rather than duplicated here — this file states *why*, the matrix states *where*.

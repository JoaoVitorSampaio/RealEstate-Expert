# ADR-007: Versioned graph migration files

**Status:** Proposed

**Date:** 2026-07-23

**Deciders:** Awaiting human decision (raised during bootstrap per `bootstrap/BOOTSTRAP_PROMPT.md` integration rule 3)

## Context

The kit defines the initial graph setup as `graph/schema.cypher` / `constraints.cypher` / `indexes.cypher` / `load.cypher` (Doc 03 §1), all idempotent and re-runnable. It does **not** define how the schema evolves *after* the initial load — e.g., adding a new label, a new relationship type, or a new required property once the graph is populated (including the eventual `USES_FEATURE`/`EXPLAINED_BY` relationships declared but not loaded in v1, Doc 01 §4.6). Without a defined mechanism, post-load schema changes risk being applied ad hoc and unreproducibly, undermining R4.

## Decision (proposed)

Introduce **versioned migration files** under `graph/migrations/NNN_description.cypher`, applied in numeric order, each idempotent (same `MERGE`/`SET` discipline as `load.cypher`), with a `graph/migrations/CHANGELOG.md` recording each migration's purpose and date. A `make migrate` target applies pending migrations in order.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| Keep editing `schema.cypher`/`constraints.cypher` directly | Fine *pre-v1* while the schema is still being established (phases 3–9), but after a stable release it loses the ability to reproducibly evolve an existing populated graph. |
| No migrations; rebuild from scratch each change | Acceptable for the seed dataset, but not once real curated data accumulates that shouldn't be discarded on every schema tweak. |
| A migration framework dependency | Adds a dependency not in Doc 00 §5 — would itself need an ADR; plain ordered `.cypher` files avoid that. |

## Consequences (if accepted)

**Positive:**
- Reproducible, ordered, idempotent schema evolution — extends R4's reproducibility guarantee beyond the initial load.
- The documentation duty (`GRAPH_MODELING_GUIDE.md` §9) gains a concrete home for post-load changes.

**Negative / trade-offs accepted:**
- A little more process per schema change — proportionate to the risk of unreproducible drift.

## Status note

**This ADR amends Doc 03 §1 (which currently defines only the four initial files).** Per the kit's rules, it stays `Proposed` until a human accepts it; until then, pre-v1 schema changes continue to edit the initial `.cypher` files directly, and the documentation duty of `GRAPH_MODELING_GUIDE.md` §9 applies regardless.

## References

Doc 03 §1, §6; Doc 01 §4.6; `docs/handbook/GRAPH_MODELING_GUIDE.md` §8–9; R4 (Doc 00 §2).

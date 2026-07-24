# Graph Modeling Guide

> The normative schema is Doc 03 (+ Doc 01 for domain rationale) — this guide does not redefine it. It states the *conventions* a contributor must follow when touching the schema, and the *process* for evolving it.

## 1. Naming conventions (already practiced in Doc 03 — formalized here)

| Element | Convention | Example |
|---|---|---|
| Node label | `PascalCase`, singular | `Property`, `Neighborhood`, `FinancingProgram` |
| Secondary label (subtype) | `PascalCase`, additional label alongside the primary | `:Property:Apartment`, `:Property:House`, `:Property:Land` |
| Relationship type | `SCREAMING_SNAKE_CASE` | `LOCATED_IN`, `HAS_AMENITY`, `PREFERS_NEIGHBORHOOD` |
| Property key | `snake_case` | `price_sale`, `security_index`, `pets_allowed` |
| Cypher parameter | `$snake_case`, matches the slot name from intent extraction where applicable | `$budget`, `$bairroA` |

These are not stylistic preferences — `SchemaService` and the Cypher validator's whitelist (Doc 06 §3.3) match against the *exact* casing in Doc 03; inventing a differently-cased label/property will fail validation, not silently work.

## 2. Property typing rules

- Types are exactly as declared in Doc 03 §2 (String, Integer, Float, Boolean, `List<String>`, `List<Integer>`) — no implicit coercion assumed anywhere downstream. `IngestionService` validates every CSV row against a Pydantic model *before* generating Cypher (Doc 05 §4 step 1); a type mismatch is a load-time error, not a runtime surprise in a query.
- Nullable properties (marked `—` in Doc 03 §2's `req` column) must be handled with `OPTIONAL MATCH` or null-safe Cypher in templates — never assumed present.
- Redundant convenience flags (e.g., `Property.accepts_financing`) are documented as redundant in Doc 01 §3.1 — the **authoritative** fact is always the relationship (`ACCEPTS → FinancingProgram`). Never write new logic that trusts the flag over the relationship; the flag exists for cheap pre-filtering only.

## 3. Constraint & index policy

- Every node label with a business key gets a **uniqueness constraint** on that key (Doc 03 §4) — this is what makes `MERGE`-based idempotent loading (Doc 03 §6, Doc 05 §4) safe. A new node label without a uniqueness constraint is a defect, not an oversight to fix later.
- Existence constraints are applied where the pinned Memgraph version supports them; where not supported, the loader's post-load validation queries are the enforcement mechanism (Doc 03 §4 implementation note) — this fallback must never be silently dropped, only the constraint syntax changes.
- Indexes (Doc 03 §5) target properties used in `WHERE`/`ORDER BY` by the templates of Doc 03 §7 — a new template that filters/sorts on a property without an index is a phase-3-or-later regression to flag, not to ship silently.

## 4. Cardinality documentation convention

Every relationship in Doc 03 §3 / Doc 01 §4 is documented with `From → To` and a cardinality notation (`N..1`, `N..0..1`, `N..N`, `1..N`). When adding a relationship type:

1. State cardinality using the same notation in the same table format.
2. If the cardinality implies a uniqueness expectation (e.g., a `Property` has at most one active `LOCATED_IN`), that expectation is enforced at ingestion time (Doc 05 §4 step 3: "a missing endpoint is an error, never a silent skip") — cardinality that's only documented but never checked is not considered modeled.

## 5. The `NEAR` threshold rule

`NEAR` edges are asserted **only** when `distance_m <= 1500` (Doc 03 §3 modeling rule 1, Doc 01 §4.3). This threshold:

- Is a curation decision, not a computed geometric fact — it's applied when the seed data is built (phase 5), documented in `data/SOURCES.md` (requirement R5).
- Must never be silently changed by a query — a template that wants "farther" POIs is a **different intent/template**, not a `NEAR` traversal with a larger implicit radius.
- Any change to this threshold value is a schema-adjacent decision and follows the same documentation duty as a schema change (§7 below), since it changes what the seed data means.

## 6. Amenity-inheritance-by-traversal rule

A property "has" a condominium's amenities via a **query-time traversal**, never duplicated data (Doc 01 §4.2, Doc 03 §3 modeling rule 2):

```
(:Property)-[:PART_OF]->(:Condominium)-[:HAS_AMENITY]->(:Amenity)
```

- Never write ingestion logic that copies a condominium's `HAS_AMENITY` edges onto its properties — this would violate the single-source-of-truth principle and desynchronize on the condominium's next update.
- Any template needing "does this property have amenity X" must traverse both the direct `Property → Amenity` edge and the 2-hop `Property → Condominium → Amenity` path (see Doc 03 §7 Q3 for the reference pattern: `[:PART_OF|HAS_AMENITY*1..2]`).

## 7. Cypher style (binding for every query in this codebase)

- **Always parameterized.** `$named_param`, never string interpolation of user-derived text (Doc 06 §3.3 check 4).
- **Always `LIMIT`.** Appended by the validator if absent, capped at `CYPHER_ROW_LIMIT` if it exceeds the cap (Doc 03 §9, Doc 06 §3.3 check 3).
- **Read-only in retrieval.** `MATCH`/`OPTIONAL MATCH`/`RETURN`/`WHERE`/`ORDER BY`/`LIMIT`/`WITH`/`UNWIND` only in any query that can be reached from `/ask` (Doc 03 §9, Doc 06 §3.3 check 1). Writes exist only in `graph/load.cypher` and `IngestionService`, run out-of-band from user requests.
- **Whitelisted schema only.** Every `:Label` and `[:REL_TYPE]` token must exist in the live schema per `SchemaService` (Doc 06 §3.3 check 2) — this is what makes the LLM-fallback generation path safe even though it's LLM-authored.
- **Depth-guarded.** Variable-length patterns capped, default `*1..3` (Doc 06 §3.3 check 5); graph expansion after retrieval separately capped by `MAX_GRAPH_HOPS` and a global node cap (default 60, Doc 06 §4).

## 8. Graph evolution & versioning strategy

The kit does not yet define a migration mechanism beyond the initial `graph/schema.cypher` / `constraints.cypher` / `indexes.cypher` / `load.cypher` (Doc 03 §1). For any schema change **after** the initial load (new label, new relationship type, new required property):

- **Proposal** (flagged as an **ADR-007 candidate**, per `bootstrap/BOOTSTRAP_PROMPT.md` integration rule 3 — not yet accepted, since it extends the kit rather than restating it): versioned migration files under `graph/migrations/NNN_description.cypher`, applied in numeric order, each idempotent (same `MERGE`/`SET` discipline as `load.cypher`), with a corresponding entry appended to a `graph/migrations/CHANGELOG.md`.
- Until that ADR is written and accepted, schema changes happen by editing `graph/schema.cypher`/`constraints.cypher`/`indexes.cypher` directly (acceptable pre-v1, while the schema is still being established across phases 3–9) — but the documentation duty in §9 below still applies unconditionally, migration mechanism or not.

## 9. Documentation duty (non-negotiable)

**Any PR that changes the graph schema must, in the same PR:**

1. Update `graph/*.cypher` (schema/constraints/indexes, and `load.cypher` if a new CSV column/file is involved).
2. Update Doc 03 (`docs/03-knowledge-graph.md`) — the schema tables are the normative documentation; a code change without a Doc 03 update is treated as incomplete.
3. Update the corresponding diagram in Doc 13 (`docs/13-diagrams.md`, node/relationship diagram — referred to as "diagram 04" in `CLAUDE.md`'s workflow rule, i.e. the Knowledge Graph diagram).

This is enforced by review, not by tooling, but it is treated as a **blocking** review item, not a suggestion — `CLAUDE.md` states it as a hard workflow rule.

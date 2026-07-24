# ADR-002: Amenities as nodes, not boolean properties

**Status:** Accepted

**Date:** 2026-07-23

**Deciders:** Project team (formalizes a kit decision — Doc 01 §3.9, Doc 02 §8)

## Context

A property/condominium has amenities (pool, gym, playground, sea view, 24h security…). These could be modeled as boolean properties on `Property` (`has_gym: true`) or as first-class `:Amenity` nodes connected by `HAS_AMENITY`.

## Decision

Model each amenity kind as an `:Amenity` node (controlled vocabulary, Doc 01 §3.9), connected via `HAS_AMENITY` from `Property` and `Condominium`.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| Boolean properties on `Property` | Requires a new property per amenity kind (schema churn); can't answer "which properties have a gym" with one traversal; can't express amenity-based similarity between properties; can't inherit condominium amenities without duplication. |
| A single `amenities: List<String>` property | Loses referential integrity (typos create phantom amenities), can't attach amenity metadata (`category`), and doesn't support the inheritance traversal. |

## Consequences

**Positive:**
- One traversal answers "which properties/condominiums have amenity X."
- Condominium amenities inherit to properties by traversal (`PART_OF → HAS_AMENITY`), never duplicated (ADR-adjacent modeling rule, Doc 03 §3 rule 2).
- Amenities carry a `category` (`leisure|security|convenience|view`) enabling grouped reasoning.

**Negative / trade-offs accepted:**
- Slightly more complex Cypher for amenity checks (must traverse both direct and 2-hop condominium paths, e.g. `[:PART_OF|HAS_AMENITY*1..2]`, Doc 03 §7 Q3) — accepted as the price of no data duplication.

## References

Doc 01 §3.9, §4.2; Doc 03 §3 (modeling rule 2); Doc 02 §8.

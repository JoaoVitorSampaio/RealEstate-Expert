# ADR-005: `EvidenceSource` abstraction as the future-ML seam

**Status:** Accepted

**Date:** 2026-07-23

**Deciders:** Project team (formalizes a kit decision — Doc 00 §6.4, Doc 02 §1.1, §8)

## Context

A separate ML price-regression project exists and is out of scope for v1 (Doc 00 §1.1). The architecture must be able to consume it later — as an external API service feeding the context builder — **without refactoring the core** (Doc 00 §6.4). The requirement is a design constraint now, not a feature.

## Decision

Define an `EvidenceSource` port (`retrieve(question, intent) -> Evidence`) with `GraphRAGSource` and `DocumentRAGSource` as its first two implementations. A future `PriceModelSource` becomes a third implementation, plugged into the context builder like the other two — no change to the pipeline's shape.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| Add the price service directly into the pipeline when needed | Would require refactoring the merge/context stage later — exactly what Doc 00 §6.4 forbids. |
| No abstraction; two hardcoded branches (graph, docs) | Adding a third source means editing the merge node's control flow — not open/closed. |
| Model the price model inside the graph now | Premature (YAGNI) and mixes a computed estimate with curated facts; the `USES_FEATURE`/`EXPLAINED_BY` relationships are *declared* in the schema (Doc 01 §4.6) but not loaded. |

## Consequences

**Positive:**
- The future ML service integrates as one more `EvidenceSource` implementation — additive, not invasive (Open/Closed at the architecture level).
- The context builder already treats evidence as a list of sources, so a third source needs no structural change.
- Keeps v1 free of speculative ML infrastructure (YAGNI).

**Negative / trade-offs accepted:**
- A port with only two implementations today carries a small "why is this abstracted?" cost — justified precisely by the named, concrete future requirement (this is not speculative abstraction; the third implementer is known).

## References

Doc 00 §6.4, Doc 01 §4.6, Doc 02 §1.1, §8; PATTERNS.md (Strategy); C4-01 (the future ML service is drawn at context level).

# ADR-004: Knowledge Graph authoritative over documents on conflict

**Status:** Accepted

**Date:** 2026-07-23

**Deciders:** Project team (formalizes a kit decision — Doc 01 §5.7, Doc 08 §1 A4, Doc 02 §8)

## Context

Two evidence sources feed the answer: graph facts (GraphRAG) and document chunks (RAG). They can disagree — e.g., a `FinancingProgram.max_property_value` in the graph vs. a different figure in a financing document. The system must have a deterministic conflict-resolution rule, not leave it to the LLM.

## Decision

On any conflict between graph facts and document text, **the Knowledge Graph prevails**, and the divergence must be stated explicitly in the answer.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| Documents authoritative | Documents are unstructured, harder to keep current, and are the complementary source by design (Doc 07 §1) — trusting them over curated graph facts inverts the Graph-First principle. |
| Let the LLM decide per-case | Non-deterministic; defeats the point of a rule; would make the anti-hallucination contract unverifiable. |
| Silently pick one | Hiding the divergence misleads the user — stating it is part of the honesty contract (Doc 08 §6 conflict phrasing). |

## Consequences

**Positive:**
- Deterministic, testable conflict behavior (`test_conflict_flow.py`, Doc 11 §3).
- Reinforces Graph-First: the graph is the source of truth, documents are complementary.
- The user is told about the divergence, preserving trust and explainability.

**Negative / trade-offs accepted:**
- If the graph is stale and the document is current, the system prevails with the stale value — mitigated by stating the divergence so the user can verify, and by keeping graph curation current (Doc 05).
- Conflict detection in v1 is pragmatic (numeric comparison for financing limits only, Doc 07 §4) — broader semantic conflict detection is out of scope.

## References

Doc 01 §5 (rule 7), Doc 08 §1 (A4), §6; Doc 07 §4; Doc 02 §8.

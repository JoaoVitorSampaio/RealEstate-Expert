# ADR-003: Template-first Cypher generation with LLM fallback + validation

**Status:** Accepted

**Date:** 2026-07-23

**Deciders:** Project team (formalizes a kit decision — Doc 06, Doc 02 §8)

## Context

The system must turn a natural-language question into a Cypher query. Pure LLM generation is flexible but unsafe and non-deterministic; pure templates are safe but can't handle novel phrasings. The seven demo questions are graded and must be demo-safe (R3, R7).

## Decision

Acquire Cypher **template-first**: each intent maps to a parameterized template (Doc 06 §3.1). Fall back to **schema-constrained LLM generation** only when no template matches or a required slot can't be defaulted (Doc 06 §3.2). **Both paths pass through the same validation gate** (Doc 06 §3.3) before execution.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| Pure LLM Cypher generation | Non-deterministic and unsafe; the seven graded questions could break unpredictably; injection surface is larger. |
| Pure templates (no LLM path) | Can't handle `general_search` or novel phrasings; brittle to question rewording. |
| LLM generation without a validation gate | Unacceptable — an LLM-authored write clause or unbounded traversal could reach Memgraph. The gate is what makes the fallback path safe. |

## Consequences

**Positive:**
- Deterministic, demo-safe behavior for the seven planned question families.
- Novel phrasings still handled, without sacrificing safety (same gate applies).
- The validation gate (read-only, schema whitelist, LIMIT, params-only, depth cap) is the single enforcement point for graph safety — exhaustively tested (Doc 11 §2.1).

**Negative / trade-offs accepted:**
- Templates must be maintained per intent (Doc 03 §7) — a maintenance cost accepted in exchange for determinism.
- A rejected generated query costs one regeneration round-trip before falling to `not_found` (Doc 06 §3.3) — bounded latency cost.

## References

Doc 06 §1, §3; Doc 11 §2.1; Doc 02 §8; PATTERNS.md (Chain of Responsibility, Template Method, Strategy).

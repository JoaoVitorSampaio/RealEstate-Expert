# ADR-001: Trilha B (property graph) over RDF/OWL

**Status:** Accepted

**Date:** 2026-07-23

**Deciders:** Project team (formalizes a kit decision — Doc 00 §2, Doc 02 §8)

## Context

The course offers two knowledge-representation tracks: Trilha A (RDF/OWL, semantic web, ontological inference) and Trilha B (labeled property graph, queried with Cypher). The system must model a relationship-rich real-estate domain (proximity, amenities, financing, builders, neighborhood indices) and drive a GraphRAG pipeline where an LLM generates/fills Cypher.

## Decision

Model the knowledge base as a **labeled property graph in Memgraph, queried with Cypher (Trilha B)**.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| Trilha A (RDF/OWL) | The domain is relationship-rich, not hierarchy/inference-heavy — it does not need OWL reasoning. RDF/OWL would add ontological machinery with no payoff for the demo questions, and integrates less directly with Cypher-generating GraphRAG pipelines. |
| Relational DB with graph-like joins | Loses native multi-hop traversal and the explainability of "the path *is* the explanation" (Doc 01 §1) — the core value proposition over a SQL filter. |

## Consequences

**Positive:**
- Cypher generation by the LLM is a well-supported, documented path.
- Multi-hop reasoning (e.g., amenity inheritance via `PART_OF → HAS_AMENITY`) is a natural traversal.
- Property-graph tooling (Memgraph Lab) gives a live "show the graph" demo moment (Doc 12 §3).

**Negative / trade-offs accepted:**
- No formal ontological inference — acceptable, since the domain rules (Doc 01 §5) are expressed as traversal templates + the agent contract, not as OWL axioms.
- The justification must appear in the academic report (Doc 00 §2 requires it).

## References

Doc 00 §2 (R1, R2, and the Trilha B rationale), Doc 02 §8, Doc 03 (schema).

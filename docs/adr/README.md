# Architecture Decision Records

Immutable log of significant architectural decisions. An accepted ADR is never edited to reverse it — a superseding ADR is written and the old one marked `Superseded by ADR-NNN`.

## Index

| ADR | Title | Status |
|---|---|---|
| [001](ADR-001-trilha-b-property-graph.md) | Trilha B (property graph) over RDF/OWL | Accepted |
| [002](ADR-002-amenities-as-nodes.md) | Amenities as nodes, not boolean properties | Accepted |
| [003](ADR-003-template-first-cypher.md) | Template-first Cypher generation with LLM fallback + validation | Accepted |
| [004](ADR-004-kg-authoritative-over-documents.md) | Knowledge Graph authoritative over documents on conflict | Accepted |
| [005](ADR-005-evidence-source-seam.md) | `EvidenceSource` abstraction as the future-ML seam | Accepted |
| [006](ADR-006-embedded-chroma.md) | Embedded ChromaDB (no separate service in v1) | Accepted |
| [007](ADR-007-graph-migrations.md) | Versioned graph migration files | Proposed |
| [008](ADR-008-requirements-docs-in-english.md) | Engineering/requirements docs in English, user-facing text in Portuguese | Accepted |
| [009](ADR-009-real-scraped-property-data.md) | Real scraped listings as the property base, curated enrichment on top | Accepted |

## Conventions

- **Numbering** is sequential and never reused, even for rejected/superseded ADRs.
- **ADR-001–006** formalize the six decisions the kit reserved (`bootstrap/BOOTSTRAP_PROMPT.md` integration rule 4; Doc 02 §8) — they are `Accepted` because the kit already made them; these files record the rationale and consequences in one place.
- **ADR-007+** are new decisions or proposed amendments raised during bootstrap. A `Proposed` ADR is a request for a human decision — it must not be treated as binding until moved to `Accepted` (integration rule 3).
- Any change to a kit document (Docs 00–13) that alters a decision requires a new ADR, not a silent edit — the kit's lowest-number-wins rule (`CLAUDE.md`) plus an ADR is how conflicts get resolved on the record.

See [`template.md`](template.md) for the ADR format.

# ADR-008: Engineering/requirements docs in English, user-facing text in Portuguese

**Status:** Accepted

**Date:** 2026-07-23

**Deciders:** Project team (decision required by `bootstrap/BOOTSTRAP_PROMPT.md` "state your choice in Delivery A")

## Context

The bootstrap prompt mandates "all engineering docs in English" but allows requirements to be bilingual ("PT for the academic report, EN for the repo — state your choice in Delivery A"). The kit's ubiquitous-language rule (Doc 01 §2) already fixes that code, graph labels, and relationship types are English, while UI, answers, and the academic report are Portuguese. A consistent, stated policy is needed so contributors don't mix languages arbitrarily.

## Decision

- **All engineering and requirements documents in this repository** (`docs/requirements/`, `docs/handbook/`, `docs/architecture/`, ADRs) are written in **English**.
- **Canonical user-facing artifacts are quoted verbatim in Portuguese**: the demo questions (Doc 00 §3), the System Prompt (Doc 08 §2), not-found phrasings (Doc 08 §6), and any string the end user sees.
- **The academic report** (produced outside this repo's code deliverables, Doc 12 §4) may be written in Portuguese, drawing on these English sources.
- **`CONTRIBUTING.md`, commit messages, and GitHub project artifacts** follow the existing repository practice (Portuguese), which predates this bootstrap and is retained for team familiarity.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| All docs in Portuguese | Contradicts the bootstrap prompt's "engineering docs in English" mandate; English aligns with the code/graph identifiers (Doc 01 §2), avoiding constant PT↔EN translation when a doc references a `relationship_type`. |
| Fully bilingual (every doc in both languages) | Doubles maintenance for a small academic team; drift between the two versions becomes its own risk. |

## Consequences

**Positive:**
- One consistent language per artifact type; no ambiguity for contributors.
- Engineering docs sit in the same language as the identifiers they describe.
- The Portuguese academic report and Portuguese user experience are unaffected — those are explicitly PT by the same rule.

**Negative / trade-offs accepted:**
- A reader who wants everything in Portuguese must read English engineering docs — acceptable, since the graded report and the running product are both Portuguese.
- A minor inconsistency exists: `CONTRIBUTING.md` and commit messages are Portuguese while the handbook is English. This is deliberate (retaining established team practice) and documented here rather than "fixed" by forcing one language everywhere.

## References

`bootstrap/BOOTSTRAP_PROMPT.md` (Mission Constraints, Delivery A instruction); Doc 01 §2; Doc 12 §2, §4; `docs/requirements/01-business-goals.md` (language note).

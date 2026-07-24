# Requirements 09 — Definition of Ready / Definition of Done

## Definition of Ready (an issue may start)

- [ ] Traces to at least one FR/NFR ([`02`](02-functional-requirements.md)/[`03`](03-non-functional-requirements.md)) or is explicitly scoped as pure infrastructure/tooling (e.g., phase02, phase04).
- [ ] Names its governing kit doc section(s) and its phase (`prompts/phaseNN.json`) — no issue starts implementation ahead of its phase's context documents being read in full (per `prompts/_global.json` global rule 1).
- [ ] Dependencies (other issues/phases it needs completed first) are identified — see the dependency order in [`07-traceability-matrix.md`](07-traceability-matrix.md) and, once produced, `project/backlog.md`.
- [ ] Acceptance criteria are stated as testable conditions (a specific test file/marker from Doc 11, or an explicit manual-review point per Table 2 of the traceability matrix).
- [ ] Does not require inventing an entity, relationship, endpoint or dependency absent from the kit (`prompts/_global.json` global rule 3) — if it would, a proposed ADR is written first and flagged, per `bootstrap/BOOTSTRAP_PROMPT.md` integration rule 3.

## Definition of Done (an issue may close)

- [ ] Implementation matches its phase's `objective` and `files_to_create_or_modify` exactly — nothing beyond scope (`prompts/_global.json` global rule 2).
- [ ] Unit tests for the modules created ship in the same change, runnable without Docker (`prompts/_global.json` global rule 9); safety-critical suites (Cypher validator, answer validator) remain exhaustive whenever touched (Doc 11 §2).
- [ ] `ruff check` and `mypy` are clean; no placeholder, dead, or TODO-driven code (`prompts/_global.json` global rules 5, 8).
- [ ] No hardcoded secret, URI, or model name; configuration flows through `pydantic-settings`/`.env` (`prompts/_global.json` global rule 8; NFR-008).
- [ ] Architecture boundaries hold: no application-layer import of a driver/SDK outside its adapter module (NFR-009/010) — verified once `test_boundaries.py` exists (phase12), enforced by review before that.
- [ ] A schema change to the Knowledge Graph (if any) updates, in the same change: `graph/*.cypher`, Doc 03, and the diagram of Doc 13 §04 — never merged separately (per `CLAUDE.md`).
- [ ] Prompts for LLM calls, if any, live as versioned files in `app/prompts/`, never inline strings (`prompts/_global.json` global rule 10; see `docs/handbook/PROMPT_GUIDE.md`, Delivery B).
- [ ] Conventional Commits used; one commit per coherent step (`prompts/_global.json` global rule 11).
- [ ] The phase's own acceptance criteria (stated in its `prompts/phaseNN.json`) are each individually verified true/false in the handoff report (`prompts/_global.json` `handoff_report_format`).
- [ ] Deviations from the kit (should be none) and open questions are reported explicitly, never silently absorbed.

## Relationship to the kit's own phase contract

This DoR/DoD does not replace the per-phase `acceptance criteria` embedded in each `prompts/phaseNN.json` — it is the constant baseline that applies **in addition to** whatever a specific phase adds. Where the two could be read as conflicting, the phase file (more specific) governs for that phase, and the conflict is flagged per the kit's amendment process rather than silently resolved.

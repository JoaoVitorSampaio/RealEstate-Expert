# Testing Guide

> Thin by design. The testing strategy is fully specified in **Doc 11 — `docs/11-testing.md`**: directory layout, the two safety-critical suites, golden-answer tests, fakes/contract testing, architecture tests, and the CI outline. This document does not restate any of that — it states *why* the strategy is shaped this way, so the rationale survives even for a reader who only skims Doc 11's tables.

## Why the pyramid is shaped this way

- **Unit tests are the base and require no I/O** (Doc 11 §1) because every port has a fake (`tests/fakes/`, Doc 11 §4) — this is a direct consequence of the Dependency Inversion discipline in `SOFTWARE_ENGINEERING.md`. If a class can't be unit-tested without Docker, that's a DIP violation to fix, not a reason to write a slower test.
- **Two suites are exhaustive, not just "well covered"**: the Cypher validator and the answer validator (Doc 11 §2) are the entire mechanical enforcement of, respectively, graph write-safety and the anti-hallucination contract. A gap in either suite is a gap in the system's actual safety guarantee, not a coverage nitpick — see `bootstrap/BOOTSTRAP_PROMPT.md`'s framing of the answer validator as "the most important" component.
- **Golden tests pin behavior against real data** (Doc 11 §3) because the seven demo questions are graded (R3, R7) — a regression here is a regression in what the course evaluator will literally see.
- **Fakes are contract-tested against real adapters** (Doc 11 §4) so that "fast unit tests" never quietly drift from what the real Memgraph/Chroma/LLM adapters actually do — a fake that passes its own tests but doesn't match reality is worse than no fake.
- **Architecture tests exist because Clean Architecture boundaries erode under time pressure** (Doc 11 §5) — see risk R-07 in `docs/requirements/08-risk-analysis.md`. This is the automated backstop for the import-boundary rules already stated in `CODING_STANDARDS.md` §1 item 7.

## Where to look for what

| Question | Answer |
|---|---|
| What markers exist and how do I run only unit tests? | Doc 11 §1 |
| What exact cases must `test_cypher_validator.py` cover? | Doc 11 §2.1 |
| What exact cases must `test_answer_validator.py` cover? | Doc 11 §2.2 |
| How are the seven demo questions tested end-to-end? | Doc 11 §3 |
| How do I add a new fake / contract test? | Doc 11 §4 |
| What import boundaries does `test_boundaries.py` check? | Doc 11 §5 |
| What does the CI pipeline run, in what order? | Doc 11 §6 |
| What's the phase-12 exit bar? | Doc 11 §7 |

## The one rule this guide adds

**A safety-critical suite (§2 above) is never reduced in scope to make a PR pass faster.** If a change to the validator seems to require removing or weakening an existing test case, that is itself the finding to report — not something to quietly resolve by deleting the case. This mirrors the Definition of Done item in `docs/requirements/09-definition-of-ready-done.md`: safety-critical suites "remain exhaustive whenever touched."

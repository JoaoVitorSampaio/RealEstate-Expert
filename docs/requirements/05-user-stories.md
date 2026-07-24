# Requirements 05 — User Stories

> Format: `As a <actor>, I want <capability>, so that <benefit>.` Each story is written to be INVEST-compliant (Independent, Negotiable, Valuable, Estimable, Small, Testable) and mapped to one intent of the taxonomy (Doc 06 §2). Acceptance criteria live in the corresponding use case ([`06-use-cases.md`](06-use-cases.md)) or FR ([`02-functional-requirements.md`](02-functional-requirements.md)) to avoid duplication.

## Intent-mapped stories (End User)

| ID | Story | Intent | FR |
|---|---|---|---|
| **US-01** | As an End User, I want to ask for properties near a point of interest within my budget, so that I can find housing close to where I study or work. | `search_near_poi` | FR-001–FR-014, FR-022 |
| **US-02** | As an End User with small children, I want a neighborhood/property recommendation weighted by safety and proximity to schools and hospitals, so that I can choose a family-appropriate home. | `family_recommendation` | FR-001–FR-014 |
| **US-03** | As an End User evaluating an investment, I want a comparison between two neighborhoods on appreciation and infrastructure, so that I can decide where to invest. | `investment_analysis` | FR-001–FR-014, FR-008 |
| **US-04** | As an End User, I want to know which properties accept a specific financing program (e.g., Minha Casa Minha Vida) and why, so that I can filter by what I can actually afford. | `financing_eligibility` | FR-001–FR-014, FR-008, FR-009 |
| **US-05** | As an End User with a pet, I want to find pet-friendly properties near parks, so that my pet's needs are covered too. | `pet_friendly_search` | FR-001–FR-014 |
| **US-06** | As an End User, I want recommendations that account for my workplace neighborhood, so that my commute stays reasonable. | `commute_recommendation` | FR-001–FR-014 |
| **US-07** | As a returning End User with a saved profile, I want a recommendation generated directly from my profile in the graph, so that I don't have to restate my preferences every time. | `profile_recommendation` | FR-001–FR-014, FR-023 |
| **US-08** | As an End User, I want to ask which neighborhood best matches a given criterion (e.g., best infrastructure), so that I can narrow my search area first. | `neighborhood_info` | FR-001–FR-014 |
| **US-09** | As an End User, I want to ask a legal question about rental contracts or condominium rules, so that I understand my rights before committing. | `legal_question` | FR-001–FR-014, FR-008 |
| **US-10** | As an End User, I want a graceful, honest answer even when my question doesn't match a known pattern, so that I never get a confusing error instead of a real response. | `general_search` | FR-002, FR-003, FR-010, FR-013 |

## Cross-cutting stories

| ID | Story | Related |
|---|---|---|
| **US-11** | As an End User, I want every answer to show which entities and relationships grounded it, so that I can trust and verify the recommendation myself. | FR-011–FR-014; A9 |
| **US-12** | As an End User, I want to be told clearly when the system doesn't have the information, instead of a guess, so that I'm never misled. | FR-010, FR-013; A6 |
| **US-13** | As a Course Evaluator, I want to rebuild the entire system with one command on a clean machine, so that I can verify reproducibility without manual setup. | FR-020; NFR-001 |
| **US-14** | As a Course Evaluator, I want a 10-minute guided demo script covering all question families plus one adversarial case, so that I can assess the anti-hallucination guarantee live. | BG-05; Doc 12 §3 |
| **US-15** | As a Data Curator, I want the seed dataset load to be idempotent, so that re-running ingestion never duplicates or corrupts the graph. | FR-020 |
| **US-16** | As a Data Curator, I want every dataset's provenance documented, so that the academic report can defend the data sources (R5). | FR-021 |
| **US-17** | As a Course Evaluator, I want the system to switch LLM providers via configuration only, so that grading isn't blocked by a single vendor's key availability. | NFR-005 |
| **US-18** | As a Course Evaluator, I want to see the exact Cypher query and graph path behind an answer, so that I can confirm the recommendation is genuinely graph-derived. | NFR-003; Doc 08 §1 (A12), Doc 10 |

## INVEST notes

- **Independent**: each intent-mapped story exercises its own template/traversal (Doc 03 §7) and can be implemented/tested without the others being done, though all share the common pipeline nodes (phase07/phase09).
- **Negotiable**: the exact wording of demo questions is illustrative (Doc 00 §3); the story is the capability, not the literal sentence.
- **Valuable**: every story traces to a business goal ([`01-business-goals.md`](01-business-goals.md)) or a graded requirement (R1–R8).
- **Estimable/Small**: implementation-sized per phase (`prompts/phase07.json`–`phase09.json`), not per story — stories describe user value, phases describe build order (see [`07-traceability-matrix.md`](07-traceability-matrix.md)).
- **Testable**: every story has at least one golden question in the coverage map (Doc 03 §8) or an explicit test file (Doc 11 §1, §3).

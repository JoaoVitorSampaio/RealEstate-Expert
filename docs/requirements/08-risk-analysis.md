# Requirements 08 — Risk Analysis

> Format: risk, likelihood, impact, mitigation, owner. Owner is a role (this is a small academic team), not necessarily a distinct person.

| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| **R-01** | LLM fabricates a citation or fact despite the grounding contract. | Medium | High (undermines BG-01, R6) | `answer_validator_node` rejects any `E#`/`R#`/`D#` not present in evidence (Doc 08 §5.2); exhaustive adversarial suite (Doc 11 §2.2) gates phase09/phase12. | AI Engineering owner (phase09) |
| **R-02** | LLM-fallback Cypher generation produces an unsafe or malformed query. | Medium | High (data-safety, demo-breaking) | Validation gate applies identically to template and LLM paths (Doc 06 §3.3); exhaustive parametrized test suite (Doc 11 §2.1) gates phase06/07. | GraphRAG owner (phase07) |
| **R-03** | Seed dataset insufficient to guarantee non-trivial answers for all 7 demo questions. | Medium (early), Low (post-curation) | High (R3 failure = grading risk) | Coverage minimums fixed in Doc 01 §6; `test_coverage_map.py` fails the build if unmet; curation happens before phase07 depends on it. | Data Curator (phase05) |
| **R-04** | Chosen LLM/embedding provider is rate-limited, paid, or unavailable during grading. | Medium | High (blocks live demo, R7) | Provider-agnostic `LLMClient` port (NFR-005); Ollama documented as a zero-cost local fallback (Doc 04 §6); pre-recorded backup demo media (Doc 12 §3). | Delivery owner (phase04, phase12) |
| **R-05** | Embedding model changed mid-project without reindexing, silently degrading RAG retrieval quality. | Medium | Medium | Embedding-consistency rule enforced by convention + README warning (NFR-006); `EMBEDDING_MODEL` change documented as requiring `make index-docs`. | Data Curator (phase08) |
| **R-06** | Memgraph constraint/index syntax at the pinned version differs from Doc 03 §4 as written. | Low–Medium | Medium | Doc 03 §4 already anticipates this with a fallback validation-query path; verified against the pinned tag in phase03/phase04. | Graph schema owner (phase03) |
| **R-07** | An application module imports a driver/SDK outside its designated adapter, silently breaking the DIP boundary. | Medium | Medium (architecture erosion, hard to catch late) | Automated architecture test (`test_boundaries.py`, NFR-009/010) runs in CI from phase12 onward; code review checklist in `docs/handbook/CODING_STANDARDS.md`. | Architecture owner (phase12) |
| **R-08** | Docker Compose startup race (Memgraph not ready when API connects). | Low | Medium (flaky demo/CI) | Healthcheck-conditioned `depends_on` only, never `sleep` (NFR-015, Doc 04 §6). | Infra owner (phase04) |
| **R-09** | 8-week academic timeline slips against the 12-phase plan. | Medium | High (incomplete grading criteria) | Phases are strictly ordered and independently gate-able (`project/sprints.md`); `Should`/`Could` FRs (FR-017, FR-019, FR-023) are the first to slip without breaking `Must` items. | Delivery owner (all phases) |
| **R-10** | Kit documents (00–12) contain an internal inconsistency discovered mid-implementation. | Low | Medium | Lowest-numbered document wins by convention (`CLAUDE.md`); any such conflict is raised as a proposed ADR amendment, never silently resolved in code. | Architecture owner (ongoing) |
| **R-11** | Secrets committed accidentally (API keys in `.env` or logs). | Low | High (security, and embarrassing in a public grading repo) | `.env` gitignored, `.env.example` empty (NFR-008); structured logs reviewed to never include secrets; pre-commit hooks (Doc 12 §5). | Security-conscious reviewer (phase02, phase12) |
| **R-12** | Prompt-injection attempt in a user question subtly alters agent behavior. | Low | Medium | Injected text is inert user-message content, never a system instruction (Doc 08 §7.2b); explicit adversarial test case (FR-024). | AI Engineering owner (phase09) |

## Risk review cadence

Reviewed at the start of each weekly sprint (`project/sprints.md`, once produced in Delivery E), consistent with the 8-week roadmap of Doc 00 §8. A materialized risk gets logged in the sprint's retrospective and, if it reveals a kit gap, raised as a proposed ADR per the integration rules of `bootstrap/BOOTSTRAP_PROMPT.md`.

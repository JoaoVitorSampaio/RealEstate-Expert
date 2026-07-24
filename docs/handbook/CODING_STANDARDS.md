# Coding Standards

> Expands the global rules of `prompts/_global.json` into enforceable, reviewable checklist items. Every item here is something a reviewer can point at a diff and reject — not a philosophy statement (see `SOFTWARE_ENGINEERING.md` for that).

## 1. Non-negotiable rules (block the PR if violated)

| # | Rule | How it's checked |
|---|---|---|
| 1 | No business logic in `app/api/routers/*`. Routers validate, call a service, translate the result to HTTP. | Code review; the router should be readable in one screen without domain reasoning in it |
| 2 | No Cypher outside `app/graph/templates.py` (fixed templates) and `app/graph/cypher_generator.py` (fallback generation). Never a Cypher string literal in a test fixture, a node, or a script — import/reuse the template. | Code review; grep for `MATCH`/`RETURN` outside those two files |
| 3 | No hardcoded prompt text. Every LLM prompt is a file under `app/prompts/`, loaded at runtime — never an f-string built inline. | Code review; grep for suspicious triple-quoted strings passed to an LLM call |
| 4 | No hardcoded secret, URI, or model name anywhere in `app/`. Everything flows through `Settings` (`pydantic-settings`). | `test_config.py`; secret-scan in CI (phase 12) |
| 5 | Dependency Injection required — no module-level singleton instantiation of an adapter, no adapter constructed inside a node/service. Only `app/api/dependencies.py` instantiates concretions. | `tests/architecture/test_boundaries.py` (phase 12); reviewable before that via grep for adapter class constructors outside `dependencies.py` |
| 6 | Public classes get a one-line docstring stating their responsibility — not restating the method list. | Code review |
| 7 | Import boundaries (Doc 11 §5): `neo4j`/`gqlalchemy` only in `app/graph/`; `chromadb` only in `app/rag/`; vendor LLM SDKs only in `app/llm/`; `app/ui/` imports nothing from `app/` except `app/schemas`. | `tests/architecture/test_boundaries.py` |
| 8 | Every Cypher execution path in the request-serving flow is read-only (`MATCH`/`OPTIONAL MATCH`/`RETURN`/`WHERE`/`ORDER BY`/`LIMIT`/`WITH`/`UNWIND` only) — enforced by `app/graph/validator.py`, not by convention. | `tests/unit/test_cypher_validator.py` |
| 9 | No placeholder, dead, or TODO-driven code; no commented-out code. If something is out of scope for the current phase, it is *not implemented*, and the gap is stated in the handoff report — never stubbed with a `TODO`. | Code review; `prompts/_global.json` global rule 5 |
| 10 | Only dependencies listed in Doc 00 §5 may be added to `pyproject.toml`. A new dependency not on that list requires a proposed ADR first. | Code review of `pyproject.toml` diffs |

## 2. Naming

- Follow the ubiquitous-language table verbatim (Doc 01 §2): `Property`, `Neighborhood`, `Condominium`, `Builder`, `Amenity`, `UserProfile`, etc. — never a synonym invented in code that isn't in that table.
- Relationship types in code (template strings, tests) match Doc 03 §3 exactly: `LOCATED_IN`, `PART_OF`, `BUILT_BY`, `HAS_AMENITY`, `NEAR`, `SERVED_BY`, `ACCEPTS`, `OFFERED_BY`, `PREFERS_NEIGHBORHOOD`, `WORKS_IN`, `INTERESTED_IN`.
- Ports are named as the capability, not the technology: `GraphRepository`, not `MemgraphInterface`; `LLMClient`, not `OpenAIWrapper`.
- Adapters are named after their concrete technology: `MemgraphRepository`, `ChromaRetriever`, `OpenAIClient`/`GeminiClient`/`AnthropicClient`/`OllamaClient`.

## 3. Function/module size

- One LangGraph node = one pipeline stage (Doc 02 §3.1 table is the canonical stage list — don't add responsibilities to a node beyond its row in that table).
- `app/graph/validator.py` implements the five checks of Doc 06 §3.3 as five distinguishable, individually testable steps (the exhaustive suite of Doc 11 §2.1 checks each independently) — do not collapse them into one monolithic `is_valid()` boolean without traceable rejection reasons.

## 4. Error handling

- Domain/application exceptions are typed and specific: `GraphUnavailable`, `InvalidCypher`, `LLMProviderError`, `ProfileNotFound`, `IngestionAlreadyRunning` (Doc 09 §3) — never a bare `Exception`.
- HTTP translation of domain exceptions happens only at the API edge (`app/api/`), via the six problem-details mappings of Doc 09 §3 — services and nodes raise domain exceptions, they never construct an HTTP response.
- A validator/parser rejection is not an exception to be caught and logged-and-ignored — it is a typed result that drives the retry/fallback path defined in Doc 06 §3.3 and Doc 08 §3/§5.

## 5. Cypher style (Doc 03 §9, Doc 06 §3)

- Always parameterized (`$named_param`), never string interpolation of user text.
- Always `LIMIT` — appended by the validator if the template/generated query omits it; capped at `CYPHER_ROW_LIMIT` if it exceeds it.
- Variable-length patterns capped (`*1..3` per Doc 06 §3.3 point 5) — an uncapped `*` is always rejected.
- Only labels/relationship types/properties present in the live schema (via `SchemaService`) may appear — this is a whitelist, not a blocklist.

## 6. Prompts (see `PROMPT_GUIDE.md` for the full catalog and versioning rules)

- One file per prompt under `app/prompts/`; each carries a changelog header (version, date, what changed and why).
- The canonical System Prompt (`app/prompts/agent_system.md`) is copied **verbatim** from Doc 08 §2 — it is not paraphrased, shortened, or "improved" without a proposed ADR, since its exact wording is the anti-hallucination contract itself.

## 7. Tests

- Every module created in a phase ships unit tests in the same change, runnable without Docker (`prompts/_global.json` global rule 9).
- The two safety-critical suites (`test_cypher_validator.py`, `test_answer_validator.py`) stay exhaustive whenever the validator they cover changes — see `TESTING_GUIDE.md` and Doc 11 §2.
- A fake implementing a port runs the same contract test suite as the real adapter (Doc 11 §4) — a fake that "looks right" but isn't contract-tested is not trusted.

## 8. Review checklist (paste into PR review)

- [ ] No rule from §1 violated
- [ ] Names match Doc 01 §2 / Doc 03 §2–3
- [ ] New Cypher, if any, lives only in `templates.py`/`cypher_generator.py` and is parameterized + `LIMIT`-bounded
- [ ] New prompt, if any, is a versioned file with a changelog header, referenced from `PROMPT_GUIDE.md`
- [ ] No adapter instantiated outside `app/api/dependencies.py`
- [ ] Unit tests included for every new module; safety-critical suites still exhaustive if touched
- [ ] No dependency added outside Doc 00 §5 without a proposed ADR
- [ ] Schema change (if any) updates `graph/*.cypher` + Doc 03 + diagram 04 in the same PR

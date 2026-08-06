<!-- Title: same format as commits — <type>(<scope>): <description> (Conventional Commits, see CONTRIBUTING.md) -->

## Description

<!-- What this PR changes and why. Reference the kit doc section(s) it implements. -->

## Related issue / phase

Closes #
Phase: <!-- e.g. phase-07 -->

## Review checklist (from docs/handbook/CODING_STANDARDS.md §8)

- [ ] No business logic in `app/api/routers/*`
- [ ] No Cypher outside `app/graph/templates.py` / `cypher_generator.py`; parameterized + `LIMIT`-bounded
- [ ] No hardcoded prompt/secret/URI/model name (prompts are versioned files in `app/prompts/`; config via `Settings`)
- [ ] No adapter instantiated outside `app/api/dependencies.py`
- [ ] Import boundaries hold (`neo4j`/`gqlalchemy` → `app/graph/`; `chromadb` → `app/rag/`; vendor SDKs → `app/llm/`; `app/ui/` → only `app/schemas`)
- [ ] Unit tests included for every new module; safety-critical suites still exhaustive if touched
- [ ] `ruff check` + `mypy` clean; no placeholder/dead/TODO code
- [ ] No dependency added outside Doc 00 §5 without a proposed ADR
- [ ] Schema change (if any) updates `graph/*.cypher` + Doc 03 + diagram 04 in the same PR
- [ ] ADR added/updated if an architectural decision was made
- [ ] Handoff report (what changed · what's left · how to verify) included below

## How to verify

<!-- Exact commands a reviewer runs (e.g. make test, make test-graph, the specific pytest -k …). -->

## Handoff report

<!-- Files created/modified · acceptance criteria met/not-met (one line each) · deviations from docs (should be none) · open questions -->

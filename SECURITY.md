# Security Policy

## Scope

This is an academic project (Doc 00 §2) with demo-grade, not production-grade, security posture (authentication and multi-tenancy are explicitly out of v1 scope, Doc 00 §4.2). Even so, the system has real security-relevant surfaces because it generates and executes Cypher and calls external LLMs. This policy covers both how to report a vulnerability and the security properties the design already guarantees.

## Reporting a vulnerability

**Do not open a public issue for a security vulnerability.** Use GitHub's private [security advisory](https://github.com/JoaoVitorSampaio/RealEstate-Expert/security/advisories/new) flow, or contact the maintainers privately (contact handle to be published with the first public release). Include: description, reproduction steps, impact, and any suggested fix. Expect acknowledgement within a few days and triage prioritized for anything affecting the guarantees below.

## Security properties the design guarantees

| Surface | Guarantee | Enforced by |
|---|---|---|
| **Cypher injection** | User text reaches queries only through `$params`, never string interpolation | Validator check 4 (Doc 06 §3.3); `test_cypher_validator.py` (Doc 11 §2.1) |
| **Graph write access from `/ask`** | The request path executes read-only Cypher only; writes happen solely via the out-of-band ingestion path | Validator check 1 (read-only clause allowlist), Doc 03 §9 |
| **Unbounded/expensive queries** | Every query is `LIMIT`-capped and variable-length paths are depth-capped | Validator checks 3 & 5 (Doc 06 §3.3) |
| **Prompt injection** | Instructions embedded in the user's question are inert data, never elevated to system instructions | Doc 08 §7.2b; adversarial test (FR-024) |
| **Fabricated facts** | Every cited `E#`/`R#`/`D#` must exist in the retrieved evidence, or the answer is rejected | `answer_validator_node` (Doc 08 §5); `test_answer_validator.py` |
| **Secret exposure** | No secret is committed; all config flows through `pydantic-settings`/`.env`; `.env` is gitignored | NFR-008; `.env.example` empty; pre-commit + CI secret discipline |
| **LLM as untrusted external system** | The LLM never originates facts; it only synthesizes from validated, retrieved context | The whole Graph-First architecture (ADR-001, Doc 08) |

## Secret handling

- Secrets (LLM API keys, DB credentials) are provided only via environment variables loaded by `Settings` (Doc 04 §4). `.env` is gitignored; `.env.example` ships with empty values.
- Structured logs (`structlog`) must never contain secrets or PII — the trace records the Cypher, counts, and latency, not credentials (Doc 06 §7).
- Never paste a real key into an issue, PR, prompt file, or test fixture.

## Dependencies

Only dependencies listed in Doc 00 §5 are permitted (`prompts/_global.json`); a new one requires a proposed ADR, which is also the checkpoint for reviewing its security posture. Version pinning (Poetry lockfile, pinned Memgraph image) supports reproducible, auditable builds (R4).

## Supported versions

Until the first release, security fixes apply to `develop`. From `v1.0-demo` onward, the tagged release commit is the supported artifact (grading target, `docs/requirements/03-non-functional-requirements.md` A-04).

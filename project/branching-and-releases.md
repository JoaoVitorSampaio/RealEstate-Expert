# Branching & Release Strategy

> The kit did not define this; `CONTRIBUTING.md` (pre-existing, Portuguese) already establishes the `main`/`develop` flow and Conventional Commits. This document is the English complement the bootstrap manifest asks for, and it aligns with — does not contradict — `CONTRIBUTING.md`. Where they overlap, `CONTRIBUTING.md` is the day-to-day reference; this file adds the SemVer/release detail and justifies each branch type.

## Branch model

Two long-lived branches, short-lived working branches off `develop`.

```
main ───────────────────────────────────────► tagged releases (v0.x per milestone, v1.0-demo final)
  ▲                                    ▲
  │ merge (release / hotfix)           │ hotfix
develop ──────────────────────────────► integration; always green
  ▲        ▲         ▲
feat/*   fix/*    docs/*   refactor/*   ← short-lived, one issue each
```

| Branch | Justification |
|---|---|
| `main` | Always a releasable, tagged state. Protected: PR + green CI required, no direct push, no force-push. Every merge is a version. |
| `develop` | Continuous-integration branch; work converges here and must stay green (CI passing). Protected: PR + green CI, no direct push. |
| `feat/*` | A new capability / implementation issue (e.g. `feat/phase07-cypher-validator`). Branches from and merges to `develop`. |
| `fix/*` | A bug fix against `develop`. |
| `docs/*` | Documentation-only changes (the bootstrap deliveries used these). Kept separate so doc PRs are trivially reviewable and don't gate on code CI beyond link/lint checks. |
| `refactor/*` | Internal change, no behavior change — separated so reviewers know to expect no functional diff. |
| `hotfix/*` | A critical fix branched from `main`, merged back to **both** `main` (new patch tag) and `develop` (so the fix isn't lost on the next release). |

Branch naming: `<type>/<phase-or-issue>-<short-description>` (matches `CONTRIBUTING.md` §3 and the suggested branch names in `project/issues.md`).

## Commits — Conventional Commits

Already specified in `CONTRIBUTING.md` §2 (types, scope, imperative mood, ≤72-char subject). Summary of types in use:

| Type | For |
|---|---|
| `feat` | user/system-visible capability |
| `fix` | bug fix |
| `refactor` | internal change, no behavior change |
| `test` | tests only |
| `docs` | documentation only |
| `chore` | build, CI, deps, config |
| `style` | formatting only |
| `perf` | performance |
| `revert` | reverts a prior commit |

The commit `type` drives the CHANGELOG section (`feat`→Added, `fix`→Fixed, etc.).

## Versioning — SemVer

`MAJOR.MINOR.PATCH`:

- **Pre-1.0 (during phases 1–11):** tags `v0.x`, one per completed milestone (Doc 12 §5) — the API and schema may change between `v0.MINOR` versions, as SemVer allows for pre-stable software.
- **`v1.0-demo`:** the final delivery tag (Doc 12 §5) — the graded, reproducible demo state.
- **Post-1.0 (future work):** MAJOR = incompatible API/graph-schema change breaking consumers; MINOR = backward-compatible capability; PATCH = fix.

The Knowledge Graph schema and prompts version independently of the software (see `CHANGELOG.md` conventions and `docs/handbook/PROMPT_GUIDE.md` §2) — a prompt tweak is not a software release.

## Release process

1. `develop` reaches a milestone's completion criteria (all its `Must` issues done, CI green).
2. Open a release PR `develop → main`.
3. On merge: tag `main` (`v0.<n>` per milestone; `v1.0-demo` at the end), and update `CHANGELOG.md` (`[Unreleased]` → the new version).
4. Deploy is `make demo` on the target machine (there is no hosted environment in v1 — grading is on a tagged commit, per `docs/requirements/03-non-functional-requirements.md` A-04).

## Hotfix process

`main → hotfix/<n>-<desc>` → fix + test that reproduces → PR to `main` (new PATCH tag) → PR (or cherry-pick) to `develop`. A hotfix without a regression test is not accepted (same rule as any fix, `CONTRIBUTING.md` §4.6).

## Branch protection (to configure on GitHub)

| Branch | Rules |
|---|---|
| `main` | Require PR, require CI green, require ≥1 CODEOWNER review, no direct push, no force-push |
| `develop` | Require PR, require CI green, no direct push |

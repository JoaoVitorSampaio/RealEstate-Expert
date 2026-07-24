# Prompt Guide

> The catalog of every LLM prompt this system uses, where it lives, and the convention for changing it. Versioning/testing *policy* is in `AI_ENGINEERING.md` §1–2; this document is the living reference table, kept in sync with `app/prompts/` as phases 7–9 implement it.

## 1. Prompt catalog

| File (`app/prompts/`) | Purpose | Owning phase | Kit source | Call settings |
|---|---|---|---|---|
| `intent.md` | Classify the question into the intent taxonomy and extract slots, strict JSON output | phase 7 | Doc 06 §2.1 | few-shot; low temperature; 1 retry → `general_search` |
| `cypher_gen.md` | Schema-constrained Cypher fallback generation when no template matches or a required slot can't be defaulted | phase 7 | Doc 06 §3.2 | receives schema whitelist + question + intent + 3–4 few-shot examples; must output `$named_params` Cypher + JSON params only |
| `rag_query.md` | Intent-aware reformulation of the question into a document-retrieval query | phase 8 | Doc 07 (retriever) | used only for doc-RAG intents (see `AI_ENGINEERING.md` §5) |
| `agent_system.md` | The canonical System Prompt — behavioral contract A1–A12, output format | phase 9 | Doc 08 §2 (verbatim) | temperature ≤ 0.2; single call; no tools |

Corrective/retry prompts (the "your response didn't follow the FORMATO DE SAÍDA…" instruction of Doc 08 §3, and the validator-error-appended Cypher regeneration of Doc 06 §3.3) are **not separate files** — they are short, mechanically-generated follow-up instructions appended to the conversation at retry time, since their content is derived from the specific validation failure, not a static template. Keep them that way; don't templatize what's inherently dynamic.

## 2. File format convention

```
<!-- version: N | updated: YYYY-MM-DD | change: <one line> -->

<prompt body>
```

- The changelog header is a single HTML comment line, first line of the file — parseable by tooling later without being visible to the LLM as an instruction (comment syntax the model has no reason to attend to, but keep it above any content the model receives, or strip it at load time — implementation detail for phase 7/9, decide and document there).
- Body content otherwise follows the exact structure defined in the owning kit doc section (e.g., `agent_system.md`'s body is the literal block in Doc 08 §2 — REGRAS OBRIGATÓRIAS numbered 1–9, FORMATO DE SAÍDA block).

## 3. Language convention

Per the ubiquitous-language rule (Doc 01 §2): prompt bodies that shape **user-facing** output (`agent_system.md`) are written in **Portuguese**, matching the required answer language (Doc 08 §1 A7). Prompts whose output is a machine-parsed structure consumed only by code (`intent.md`'s JSON schema instructions, `cypher_gen.md`'s Cypher-generation instructions) may use English scaffolding around the instructions, but any few-shot **example question text** in them must be Portuguese, since real user questions are Portuguese (Doc 00 §3) and few-shot examples should match production input distribution.

## 4. Change process

1. Edit creates a **new version** of the file content (increment the changelog header) — never a silent overwrite without updating the header.
2. Run the three test layers of `AI_ENGINEERING.md` §2 (format, golden, adversarial) against the new version.
3. If the change alters any A1–A12 rule of the System Prompt specifically, it needs a proposed ADR (`bootstrap/BOOTSTRAP_PROMPT.md` integration rule 3) before merge — the System Prompt's wording is not a stylistic choice, it's the enforcement mechanism for the anti-hallucination contract.
4. State in the PR which test layers were run and their result — a prompt change with no test evidence is not reviewable.

## 5. What does *not* belong in `app/prompts/`

- One-off debugging prompts used during development — never commit exploratory prompt text as if it were a system file.
- Corrective/retry instructions (see §1) — they're derived at runtime, not static.
- Anything that would duplicate content already normatively defined elsewhere (e.g., don't paste the full intent taxonomy table into `intent.md`'s comment — reference Doc 06 §2 and keep the file focused on the instruction itself).

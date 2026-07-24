# GraphRAG Guide

> Narrative walkthrough of the pipeline for contributors implementing or reviewing phases 6–9. The authoritative mechanics are Doc 06 (GraphRAG) and Doc 08 (agent); this guide adds the failure-mode/fallback view and the routing decision table that the kit states but doesn't tabulate in one place.

## 1. The pipeline, stage by stage

```
Question (PT)
   ↓
[1] Intent Detection
   ↓
[2] Cypher Acquisition (template or LLM fallback)
   ↓
[3] Validation
   ↓
[4] Traversal (Memgraph)
   ↓
[5] Expansion
   ↓
[6] Ranking
   ↓
[7] Context (merge with document evidence)
   ↓
[8] Grounding-constrained LLM generation
   ↓
[9] Answer Validation
   ↓
GroundedAnswer
```

Each stage below: what it does, where it lives, and — the part this guide adds — **what happens when it fails**.

### [1] Intent Detection (`app/agents/intent.py`, Doc 06 §2)

One LLM call, few-shot, strict JSON, parsed into `Intent{name, slots}`.

- **Failure mode**: JSON parse failure.
- **Fallback**: one retry; second failure → `general_search` intent (never a pipeline crash; `general_search` is a first-class, always-handleable intent, not an error state).

### [2] Cypher Acquisition (`app/graph/templates.py` + `app/graph/cypher_generator.py`, Doc 06 §3)

Template-first: the intent selects a parameterized template (§3 below has the full per-intent table). LLM-fallback only when the intent is `general_search` or a required template slot is missing and can't be defaulted.

- **Failure mode**: no template matches and the LLM path also fails to produce a schema-valid query.
- **Fallback**: falls through to stage [3]'s rejection path — see below, this stage does not fail silently on its own, it just hands an unvalidated candidate forward.

### [3] Validation (`app/graph/validator.py`, Doc 06 §3.3)

Five checks: read-only, schema whitelist, `LIMIT` enforced/capped, params-only (no inline user literals), depth guard.

- **Failure mode**: any check fails.
- **Fallback**: exactly **one** regeneration attempt with the validator's rejection reason appended to the LLM prompt. If the second attempt also fails, the evidence is marked `not_found` with a reason — **the user never sees a raw validator error or a raw Cypher error**; this degrades directly toward the not-found answer path (stage [9]), not an HTTP 500 (an HTTP 500 is reserved for *post-validation* execution failures per Doc 09 §3, a different, rarer case).

### [4] Traversal (`app/graph/repository.py` — `MemgraphRepository`, Doc 06 §4)

Executes the validated, parameterized query; collects rows **and paths** (paths are what feeds `graph_paths` in the final answer — never discard them for "just the rows").

- **Failure mode**: Memgraph unreachable.
- **Fallback**: `GraphUnavailable` domain exception → `503` at the API edge (Doc 09 §3) — this is a genuine infrastructure failure, not a content-empty case, and must not be reported to the user as "not found."

### [5] Expansion (same module as [4], Doc 06 §4)

For up to 10 distinct result nodes, fetch 1-hop neighborhood restricted to informative relationship types (`LOCATED_IN`, `HAS_AMENITY`, `NEAR`, `ACCEPTS`, `PART_OF`, `BUILT_BY`), bounded by `MAX_GRAPH_HOPS` and a global node cap (default 60).

- **Failure mode**: none that differs from [4] — expansion queries go through the same validated-execution path. There is no separate "expansion failed" state; a capped expansion that returns fewer neighbors than hoped is not a failure, it's the cap working as designed.

### [6] Ranking (`app/graph/ranker.py`, Doc 06 §5)

Deterministic, intent-specific scoring (family/investment/proximity/profile formulas — Doc 06 §5) keeps the top N (default 5).

- **Failure mode**: none — this is pure computation over already-retrieved data, no I/O, so it has no failure mode of its own. If it ever needs one (e.g., a scoring formula throws on unexpected null data), that is a bug to fix, not a case to design a fallback around.

### [7] Context / Grounding (`merge_context_node`, Doc 06 §6)

Builds the block: graph facts first (`[E#]`/`[R#]`), then document excerpts (`[D#]`) if the intent routes to doc-RAG (§3 table below), conflicts flagged, token-budgeted (see `AI_ENGINEERING.md` §6).

- **Failure mode**: zero evidence after graph + (conditional) document retrieval.
- **Fallback**: explicit `CONTEXTO VAZIO` marker — this **forces** the not-found generation path deterministically; it is not left to the LLM's judgment to notice the context is thin.

### [8] LLM Generation (`generation_node`, Doc 08 §1–2)

Single call, canonical System Prompt, temperature ≤ 0.2, context from [7] plus the question — nothing else.

- **Failure mode**: LLM provider error (rate limit, timeout, auth) after retries.
- **Fallback**: `LLMProviderError` → `502` at the API edge (Doc 09 §3) — again, an infrastructure failure, distinct from a content not-found case.
- **Failure mode (parse)**: output doesn't match the required FORMATO DE SAÍDA sections.
- **Fallback**: one corrective retry ("Sua resposta não seguiu o FORMATO DE SAÍDA…"), then degrade to a safe not-found `GroundedAnswer` with `confidence=Baixo` (Doc 08 §3).

### [9] Answer Validation (`answer_validator_node`, Doc 08 §5)

Five checks: format complete; citations exist in evidence when evidence non-empty; not-found phrasing with no factual claims when evidence empty; confidence matches rubric (downgrade-only); language is Portuguese.

- **Failure mode**: any check fails.
- **Fallback**: one corrective regeneration loop (back to [8] with the validator's specific failure appended), then safe degradation to a not-found answer, `confidence=Baixo`, logged as a validator-forced degradation in the trace (distinguishable in logs from a "genuine" not-found that originated at stage [7]).

## 2. Template vs. LLM-fallback — when each path fires

```mermaid
flowchart TD
    A[Intent classified] --> B{Template exists for this intent<br/>AND all required slots present/defaultable?}
    B -->|Yes| C[Template path: fill $params, no LLM Cypher authoring]
    B -->|No| D[LLM-fallback path: schema-constrained generation]
    C --> E[Validation - stage 3]
    D --> E
```

- The **template path** is preferred and covers, by design, all seven demo questions (Doc 06 §1 design principle, ADR-003) — it is deterministic and demo-safe.
- The **LLM-fallback path** exists for novel phrasings / `general_search` — it goes through the *identical* validation gate (Doc 06 §3.3 opening line: "both paths pass through it"). The fallback is not a "lower trust" path with weaker checks; it's the same checks applied to a less predictable input.
- A template intent that unexpectedly needs the fallback (a required slot the template can't default) is a signal the template or the slot-extraction logic may need revisiting — not something to route around by loosening validation.

## 3. Hybrid-retrieval decision table (per intent)

| Intent | Graph retrieval | Document retrieval | Rationale |
|---|---|---|---|
| `search_near_poi` | Always | No | Fully answerable from `NEAR`/`LOCATED_IN` traversal (Doc 03 §7 Q1) |
| `family_recommendation` | Always | No | Domain rule is graph-structural (security index + school/hospital proximity, Doc 01 §5.1) |
| `investment_analysis` | Always | Yes | Neighborhood indices are graph facts; zoning/appreciation narrative benefits from `plano_diretor_trechos.md` |
| `financing_eligibility` | Always | **Yes (required)** | Program eligibility is a graph fact (`ACCEPTS`/`max_property_value`); the textual program rules justifying it live only in documents (`mcmv_regras.md`/`sbpe_regras.md`) |
| `pet_friendly_search` | Always | No | `pets_allowed` + `NEAR → Park` fully graph-derived |
| `commute_recommendation` | Always | No | `WORKS_IN`/`SERVED_BY` traversal (Doc 03 §7 Q5) |
| `profile_recommendation` | Always | Conditional | Depends on the resolved profile's `transaction_goal`; may pull in financing or investment documents transitively |
| `neighborhood_info` | Always | No | Neighborhood index properties are directly queryable |
| `legal_question` | Optional | **Yes (required)** | Contract/regulation questions are primarily document-answerable (`lei_inquilinato_resumo.md`, `regulamento_condominio_exemplo.md`); the graph may still ground a specific property/condominium reference if named |
| `general_search` | Always (via LLM-fallback Cypher) | Conditional | No template; document retrieval decided case-by-case since the intent itself is a catch-all |

This table is the authoritative source for the conditional edge `intent_node → doc_retriever` (Doc 02 §3.2) — a new intent added later must get a row here in the same PR that adds it (documentation duty, mirrors `GRAPH_MODELING_GUIDE.md` §9).

## 4. Observability across the pipeline

Every stage above logs into the single per-question trace (Doc 06 §7): intent+slots, acquisition path, cypher executed, validation outcome, row/entity/relationship counts, expansion size, ranking scores, context tokens, then (from stage 8–9) confidence and validator verdicts — one `correlation_id` ties the whole trace together and is what `GET /ask`'s `trace` field and the UI's trace panel both render (see `AI_ENGINEERING.md` §10).

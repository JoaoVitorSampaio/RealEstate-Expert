# AI Engineering

> Prescriptive rules for how this repository does prompt engineering, grounding, hallucination prevention, retrieval routing, embeddings, model selection, and evaluation. References the kit rather than restating it — the *why* lives in Doc 06/07/08, this document is the *what a contributor must do*.

## 1. Prompt engineering standards & versioning

- Every LLM call in the system is backed by a file under `app/prompts/`, never an inline string (Coding Standard §6).
- One file per prompt purpose: `intent.md`, `cypher_gen.md`, `agent_system.md`, `rag_query.md` (Doc 06 §2.1, §3.2; Doc 08 §2; Doc 07 §retriever).
- Each prompt file carries a **changelog header**:
  ```
  <!-- version: 2 | updated: 2026-XX-XX | change: tightened not-found phrasing per Doc 08 §6 -->
  ```
- `app/prompts/agent_system.md` is the canonical System Prompt (Doc 08 §2) copied **verbatim** — its exact wording *is* the anti-hallucination contract; a change to it is a change to system behavior and needs a proposed ADR if it alters any of the A1–A12 rules.
- A prompt change is reviewed like a contract change: it must state which golden/adversarial test cases (Doc 11 §3, §2.2) were re-run and with what result.

## 2. Prompt testing approach

Three layers, escalating in cost:

1. **Format tests** — the LLM output, given the prompt, is always parseable by the target schema (`Intent`, the `GroundedAnswer` output-section format). Run against a fake/scripted LLM in CI.
2. **Golden tests** (Doc 11 §3) — the seven demo questions, with `FakeLLMClient` returning canned but realistic outputs, assert the expected intent, acquisition path, and citation shape.
3. **Adversarial tests** (Doc 08 §7.2) — out-of-graph entity question, prompt injection, fabricated-citation simulation. These must run against the real prompt text, not a stub, since they test the prompt's own resistance.

A prompt version is not promoted until all three layers pass. Rollback is trivial: point back at the previous file version (no code redeploy required, since the loader always reads the current file content).

## 3. Grounding rules — the E#/R#/D# citation discipline

- Every fact placed in the merged context block gets a **stable id**: `E#` for graph entities, `R#` for graph relationships, `D#` for document chunks (Doc 06 §6).
- The generation prompt requires citing these ids; the answer is *not* considered grounded merely because it "sounds right" — grounding is checked programmatically (`answer_validator_node`, Doc 08 §5), never assumed from good LLM behavior.
- A citation that does not correspond to an id actually present in the evidence is a **fabricated citation** and is always rejected, regardless of whether the fact is otherwise true — this is deliberate: the system does not get credit for accidentally-correct unsupported claims.
- Rule of precedence when Knowledge Graph and document evidence disagree: **the graph wins**, and the divergence is stated in the answer (Doc 01 §5 rule 7, Doc 08 §1 A4).

## 4. Hallucination-prevention checklist (maps to the Doc 08 §5 validator)

Before merging any change that touches generation or validation, confirm:

- [ ] The generation call receives *only* the System Prompt + question + merged context — nothing else (Doc 08 §1, "no tool use, single-turn").
- [ ] `CONTEXTO VAZIO` (empty evidence) always routes to the canonical not-found phrasing, never to a "best effort" answer (Doc 06 §6, Doc 08 §6).
- [ ] Every `E#`/`R#`/`D#` cited exists in the evidence passed to that specific call (Doc 08 §5 check 2).
- [ ] Confidence is **downgrade-only** relative to the model's stated level — the validator never raises it (Doc 08 §4).
- [ ] Prompt-injection text inside the user's `question` is passed through as inert message content, never elevated to instruction status (Doc 08 §7.2b).
- [ ] A validator failure triggers exactly one corrective retry, then safe degradation — never a silent second guess (Doc 08 §5).

## 5. GraphRAG vs. RAG routing strategy

Routing is decided by **intent**, not by a runtime heuristic on the question text (Doc 06 §2 table, "Doc-RAG branch?" column):

| Route documents are fetched for | Route documents are skipped for |
|---|---|
| `investment_analysis`, `financing_eligibility`, `legal_question`, `profile_recommendation` (conditional) | `search_near_poi`, `family_recommendation`, `pet_friendly_search`, `commute_recommendation`, `neighborhood_info`, `general_search` (default) |

The graph branch (`graph_retriever`) always runs; the document branch (`doc_retriever`) is a **conditional edge** off `intent_node`, never a fallback triggered only when the graph result is empty (Doc 02 §3.2) — that would blur which evidence is authoritative for which question type. If a graph-only intent returns empty, the correct behavior is the not-found path, not an ad hoc doc-RAG rescue.

## 6. Context-window budget policy (Doc 06 §6)

- Hard token budget, default 3000 tokens, configured (not hardcoded) via `Settings`.
- Section order is fixed: graph facts (`### FATOS DO GRAFO`) always first — they are authoritative — then documents (`### DOCUMENTOS`), then conflicts (`### CONFLITOS`) if any.
- Pruning order when over budget: expanded neighbors first → lowest-ranked entities next → lowest-scored document chunks last → **never** drop the direct answer rows (the entities that directly matched the query, as opposed to their expansion neighborhood).
- Empty evidence after pruning still produces the explicit `CONTEXTO VAZIO` marker — pruning never silently produces an empty block without that marker.

## 7. Embedding strategy & reindex policy (R8)

- `EMBEDDING_PROVIDER`/`EMBEDDING_MODEL` are configured once and used identically for indexing (`make index-docs`) and querying (`doc_retriever`) — this consistency is the letter of requirement R8.
- The indexer's `manifest.json` records the embedding model used; a live mismatch between `Settings.EMBEDDING_MODEL` and the manifest **aborts startup with a clear error** (phase 8 rule) — it never silently serves stale-embedding retrieval.
- Changing `EMBEDDING_MODEL` always requires a full `make index-docs` re-run; this is documented in the README (phase 12), not just in code comments.

## 8. Model routing & temperature policy

| Call | Model | Temperature | Notes |
|---|---|---|---|
| Intent classification | configured `LLM_MODEL`, few-shot, strict JSON | low (deterministic classification is the goal) | one retry on parse failure, then `general_search` (Doc 06 §2.1) |
| Cypher fallback generation | configured `LLM_MODEL`, schema-constrained | low | validated regardless of temperature — temperature does not substitute for validation |
| Answer generation | configured `LLM_MODEL` | **≤ 0.2** (Doc 08 §1) | single call, no tools, no multi-turn |
| Embeddings | configured `EMBEDDING_MODEL` | n/a | must match between index and query (§7) |

Provider selection (`LLM_PROVIDER` ∈ `openai|gemini|anthropic|ollama`) is a Strategy behind `LLMClient`, resolved by a factory reading `Settings` — switching providers is a `.env` change, never a code change (NFR-005, `docs/requirements/03-non-functional-requirements.md`).

## 9. Evaluation strategy

Three layers (mirrors §2 but as an ongoing quality practice, not just a pre-merge gate):

1. **Golden tests** — the 7 demo questions, run against the seeded graph with a fake LLM, asserting intent/path/coverage-minimums (Doc 11 §3).
2. **Adversarial suite** — out-of-graph question, prompt injection, fabricated-citation simulation (Doc 08 §7.2); zero tolerance for regressions here.
3. **Manual demo rubric** — the live 10-minute script (Doc 12 §3) is itself an evaluation instrument: it exercises grounded answer, doc-RAG branch, profile-driven recommendation, and one honest not-found case, in front of a human evaluator.

There is no numeric "quality score" invented beyond what the kit already defines (grounding pass/fail, confidence rubric downgrade correctness, coverage minimums) — adding one would be scope creep the course does not ask for.

## 10. Explainability — the trace panel contract

Every `GroundedAnswer.trace` (Doc 09 §1 example payload) is the explainability artifact, not an afterthought:

- `intent` + `slots`: how the question was understood.
- `cypher_acquisition` (`template`|`llm`) + `cypher_executed`: exactly what was asked of the graph.
- `row_count`, `doc_chunks`: how much evidence was found.
- `latency_ms`, `correlation_id`: operational transparency.

The UI (Doc 10) renders this as a human-readable trace expander, never a raw JSON dump (phase 11 rule) — explainability is a UX requirement, not just a debugging log.

## 11. Future MCP & multi-agent support — explicitly YAGNI-fenced

**Not implemented in v1. Do not scaffold either of these ahead of need:**

- **Multi-agent**: the LangGraph workflow already models the pipeline as an explicit state graph (Doc 02 §3), which is *structurally* what would let a future specialized agent (e.g., a dedicated investment-comparison agent) be added as a new node/conditional edge — but no such agent exists now, and none should be added speculatively. If a real need arises post-v1, it is proposed via ADR, not silently introduced.
- **MCP**: `AskService` already exposes a clean, narrow interface (Doc 02 §4) that *could* be fronted by an MCP server adapter later, analogous to the FastAPI adapter — but building that adapter now, with no consumer, would be dead code per Coding Standard §1.9. Not in scope for any of the 12 phases.

Both are noted here only so a future contributor doesn't have to rediscover *why* they're absent — the seam exists structurally; the implementation does not, on purpose.

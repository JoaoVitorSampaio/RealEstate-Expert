# Document 06 — GraphRAG Pipeline

> **RealEstate Expert** — Specification, Phase 6
> **Depends on:** Documents 00–05
> **Rule for the agent:** The core of the system. Implemented in Prompt 07 (`app/graph/` + graph nodes of the LangGraph flow — nothing else).

---

## 1. Pipeline overview

```
Question (PT)
   ↓
Intent Detection  ──────────► Intent + slots (structured)
   ↓
Cypher Acquisition
   ├── (a) Template match  ── preferred path
   └── (b) LLM generation  ── fallback, schema-constrained
   ↓
Query Validation  ── read-only · schema whitelist · LIMIT enforced
   ↓
Graph Traversal (Memgraph)
   ↓
Context Expansion  ── +1..MAX_GRAPH_HOPS around result nodes (bounded)
   ↓
Ranking & Pruning  ── top results by domain-rule score
   ↓
GraphEvidence  {rows, paths, entities, relationships, cypher_executed}
```

Design principle (ADR-003): **template-first, LLM-fallback**. Templates give deterministic, demo-safe behavior for the seven planned question families; the LLM generator handles novel phrasings without sacrificing safety (validation gate applies to both paths).

---

## 2. Intent taxonomy

| Intent | Example (PT) | Slots extracted | Doc-RAG branch? |
|---|---|---|---|
| `search_near_poi` | "perto da UFPB até R$2.000" | poi_type, poi_name, budget, transaction | no |
| `family_recommendation` | "tenho filhos pequenos…" | budget?, transaction? | no |
| `investment_analysis` | "vale a pena investir…", "Bairro A ou B?" | neighborhoods[], property_id? | yes (plano diretor) |
| `financing_eligibility` | "aceita Minha Casa Minha Vida?" | program?, property_id?, budget? | **yes** |
| `pet_friendly_search` | "permitem pets perto de parques" | budget?, transaction? | no |
| `commute_recommendation` | "trabalho no centro…" | work_neighborhood, budget? | no |
| `profile_recommendation` | "qual imóvel você recomenda?" (+ profile_id) | profile_id | conditional |
| `neighborhood_info` | "qual bairro tem melhor infraestrutura?" | criteria | no |
| `legal_question` | "posso rescindir o contrato…?" | topic | **yes** (KG optional) |
| `general_search` | fallback | free filters | no |

Slot model: Pydantic `Intent` with `name: IntentName` + `slots: dict[str, Any]` validated per intent.

### 2.1 Intent node implementation

- Single LLM call, few-shot prompt (`app/prompts/intent.md`), **strict JSON output** parsed into the Pydantic model; on parse failure → 1 retry → `general_search`.
- Slot normalization: money strings → int BRL ("2 mil", "R$ 450.000"); neighborhood aliases table ("cidade universitária" → Bancários region names as loaded).

---

## 3. Cypher acquisition

### 3.1 Templates (`app/graph/templates.py`)

One parameterized template per intent, derived from Doc 03 §7 (Q1–Q7 + neighborhood_info). Templates are **parameterized Cypher strings + a Pydantic params model** — slots map to `$params`, never string interpolation (injection safety).

### 3.2 LLM fallback generator (`app/graph/cypher_generator.py`)

Used when: intent = `general_search`, or a required slot is missing from the matched template and cannot be defaulted.

Prompt contract (`app/prompts/cypher_gen.md`):
- receives the **schema whitelist** (labels, rel types, properties from `SchemaService`), the question, the intent, and 3–4 few-shot examples;
- must output **only** a Cypher query using `$named_params` + a JSON params object;
- explicitly instructed: read-only clauses only; `LIMIT` mandatory; use only whitelisted schema elements.

### 3.3 Validation gate (`app/graph/validator.py`) — both paths pass through it

Checks (reject with typed error on failure):
1. **Read-only**: first token ∈ {`MATCH`,`OPTIONAL`}; forbidden anywhere (word-boundary, case-insensitive): `CREATE`, `MERGE`, `DELETE`, `DETACH`, `SET`, `REMOVE`, `DROP`, `CALL`, `LOAD`;
2. **Schema whitelist**: every `:Label` and `[:REL_TYPE]` token must exist in the live schema (via `SchemaService`, cached);
3. **LIMIT**: append `LIMIT $row_limit` if absent; cap any explicit LIMIT at `CYPHER_ROW_LIMIT`;
4. **Params only**: no inline string literals originating from user text (templates may contain fixed literals like `'UFPB'` only when defined in code);
5. Optional depth guard: variable-length patterns capped at `*1..3`.

A rejected LLM-generated query triggers **one** regeneration with the validator's error appended; second failure → GraphEvidence marked `not_found` with reason (never a raw error to the user).

---

## 4. Traversal & context expansion (`app/graph/repository.py` — `MemgraphRepository`)

1. Execute validated Cypher with params; collect rows **and paths**.
2. **Expansion**: for each distinct result node (up to 10), fetch its 1-hop neighborhood restricted to *informative* relationship types (`LOCATED_IN`, `HAS_AMENITY`, `NEAR`, `ACCEPTS`, `PART_OF`, `BUILT_BY`) — bounded by `MAX_GRAPH_HOPS` and a global node cap (default 60). Expansion enriches justifications ("o imóvel também fica a 400 m do Hospital X") without exploding context.
3. Serialize to `GraphEvidence`:

```
GraphEvidence:
  cypher_executed: str
  params: dict
  entities: list[Entity {label, key, properties}]
  relationships: list[Rel {type, from_key, to_key, properties}]
  paths: list[list[str]]        # e.g. ["Property(prop-012)","NEAR(350m)","University(UFPB)"]
  row_count: int
  not_found: bool
  not_found_reason: str | None
```

---

## 5. Ranking & pruning (`app/graph/ranker.py`)

Domain-rule scores (Doc 01 §5) applied before context building, keeping top N (default 5) result entities:

- family intent: `0.5·security_index/10 + 0.3·school_proximity + 0.2·park_bonus`;
- investment: `0.6·appreciation_norm + 0.4·infrastructure_norm (+0.1 builder_reputation bonus)`;
- near-POI / pet / commute: ascending `distance_m`, tie-break price;
- profile: weighted mix of budget slack, preference `weight`, shared bus lines.

Scores are attached to entities (`_score`) so the LLM can order the recommendation, and are displayed in the UI trace (transparency).

---

## 6. Context Builder (`merge_context_node`, shared with Doc 07)

Builds the grounding block consumed by generation:

```
### FATOS DO GRAFO (fonte autoritativa)
[E1] Property prop-012 "Apto 2qts Bancários" — price_rent: 1800, pets_allowed: true …
[E2] University UFPB
[R1] (E1)-NEAR{distance_m:350}->(E2)
[R2] (E1)-LOCATED_IN->(Neighborhood Bancários {security_index: 7.5})
CAMINHOS: Property(prop-012) → NEAR(350m) → University(UFPB)

### DOCUMENTOS (fonte complementar)
[D1] mcmv_regras.md §2: "…" (score 0.87)

### CONFLITOS
(nenhum) | [E3] diverge de [D2]: prevalece o grafo.
```

Rules: stable IDs (`E#`, `R#`, `D#`) so the answer can cite them; graph section always first; hard token budget (default 3000 tokens) — pruning order: expanded neighbors → lowest-ranked entities → lowest-scored chunks (never drop the direct answer rows); empty evidence produces an explicit `CONTEXTO VAZIO` block, which forces the "não encontrado" answer path (Doc 08).

---

## 7. Observability

Per question, log (JSON, one correlation id): intent + slots, acquisition path (template|llm), cypher, validation outcome, row/entity/rel counts, expansion size, ranking scores, context tokens. The `GroundedAnswer` returned to the UI carries `trace` with the same data (demo transparency: "mostrar o caminho percorrido no grafo").

## 8. Acceptance criteria (Prompt 07)

1. Each of the 7 demo questions (Doc 03 §8) resolves via **template path** and returns ≥ the minimum results against the seeded graph.
2. Validator blocks: write clauses, unknown labels/rels, missing LIMIT, injection via slot strings (unit tests enumerate cases).
3. LLM-fallback path produces a valid query for ≥ 1 novel question in integration tests (mock LLM acceptable).
4. `GraphEvidence.paths` non-empty whenever `row_count > 0`.
5. No application-layer import of the `neo4j`/`gqlalchemy` driver outside `MemgraphRepository` (architecture test).

---

**End of Document 06. Next: Document 07 (Document RAG).**

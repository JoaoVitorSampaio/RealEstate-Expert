# Document 07 — Document RAG

> **RealEstate Expert** — Specification, Phase 7
> **Depends on:** Documents 00–06
> **Rule for the agent:** Classic RAG over the domain document base. Implemented in Prompt 08-A (`app/rag/` — nothing else).

---

## 1. Role in the system

Document RAG is the **complementary** evidence source. It supplies textual/normative knowledge the graph does not model: financing program rules, tenancy law, condominium bylaws, zoning excerpts, purchase checklists. It never overrides the graph (conflict rule, Doc 01 §5.7) and only runs for intents flagged in Doc 06 §2.

```
data/documents/*.md|*.pdf
   ↓ parse
   ↓ chunk
   ↓ embed  (EMBEDDING_MODEL — same for indexing and querying, R8)
   ↓ ChromaDB (persisted collection)
        ↑
   query embedding ← reformulated question
   ↓ top-k + metadata filter (doc_type by intent)
   ↓ score threshold
DocEvidence {chunks, metadata, scores}
```

---

## 2. Indexing pipeline (`app/rag/indexer.py`, invoked by `IngestionService.index_documents()`)

1. **Parsing**: `.md` read directly; `.pdf` via `pypdf` text extraction (spec requires PDF support even though the seed base is Markdown).
2. **Chunking**: recursive character splitting, `CHUNK_SIZE=800` chars, `CHUNK_OVERLAP=120`, splitting preferentially on headings/paragraphs; heading breadcrumb prepended to each chunk (e.g., `"MCMV > Faixa 2 > Limites"`) for self-contained chunks.
3. **Metadata per chunk**: `source_file`, `doc_type` (`financing` | `legal` | `condominium` | `zoning` | `guidance` — from a mapping table in config), `section`, `chunk_index`, `indexed_at`, `embedding_model`.
4. **Embedding**: through the `LLMClient.embed()` port — provider set by `EMBEDDING_PROVIDER`/`EMBEDDING_MODEL`.
5. **Persistence**: Chroma `PersistentClient(CHROMA_DIR)`, collection `documents`; deterministic chunk ids (`sha1(source_file + chunk_index)`) → re-indexing is idempotent; a `manifest.json` records file hashes + embedding model, and a model change forces full re-index with a warning (R8 enforcement).

## 3. Retrieval (`app/rag/retriever.py` — `ChromaRetriever` implementing `DocumentRetriever`)

1. **Query construction**: intent-aware reformulation — e.g. for `financing_eligibility` with program slot: `"regras e limites do programa {program} para financiamento de imóvel"`. Template per intent in `app/prompts/rag_query.md`; fallback = raw question.
2. **Filtering**: Chroma `where={"doc_type": {"$in": [...]}}` per intent (financing→`financing`; legal_question→`legal`; investment→`zoning`+`guidance`; condominium topics→`condominium`).
3. **Top-k**: `TOP_K_DOCS` (default 4); **similarity threshold** (cosine distance ≤ 0.6 — tune during integration): below-threshold chunks are dropped; zero surviving chunks → `DocEvidence.not_found = true` (the agent must then answer from the graph alone or state absence — never pad with weak chunks).

```
DocEvidence:
  chunks: list[Chunk {id, text, source_file, doc_type, section, score}]
  query_used: str
  not_found: bool
```

## 4. Merge contract (with Doc 06 §6)

- Documents render **after** graph facts, labeled `fonte complementar`, IDs `D#`.
- Conflict detection v1 (pragmatic): numeric comparison for financing limits — if a graph `FinancingProgram.max_property_value` differs from a value in a retrieved financing chunk, emit a `CONFLITOS` entry (graph wins, divergence stated). Anything more is out of scope.
- Token budget: doc section capped at 40% of the context budget.

## 5. Acceptance criteria (Prompt 08-A)

1. `make index-docs` indexes the seed base; re-run changes nothing (idempotency).
2. `financing_eligibility` questions retrieve ≥ 1 chunk from `mcmv_regras.md`/`sbpe_regras.md` on the seeded base.
3. Non-document intents perform **zero** Chroma calls (verified via fake).
4. Switching `EMBEDDING_MODEL` without re-indexing raises a clear startup error (manifest check).
5. No import of `chromadb` outside `app/rag/` (architecture test).

---

**End of Document 07. Next block: Documents 08–12 (Agent, API, Frontend, Testing, Deployment).**

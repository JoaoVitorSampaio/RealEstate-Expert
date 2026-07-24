# ADR-006: Embedded ChromaDB (no separate service in v1)

**Status:** Accepted

**Date:** 2026-07-23

**Deciders:** Project team (formalizes a kit decision — Doc 04 §2.5, Doc 02 §8)

## Context

The document-RAG branch needs a vector store. Chroma can run as a separate client/server container or embedded in the host process via `PersistentClient(path=...)`. The system targets a course demo that must bootstrap in one command on a notebook, within ~2 GB RAM (Doc 04 §6).

## Decision

Run **ChromaDB embedded inside the `api` process** with `PersistentClient(CHROMA_DIR)`, backed by the `chroma_data` volume. No separate Chroma container in v1.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| Separate Chroma client/server container | One more service, network config, and memory footprint — unjustified for demo-scale document volume. |
| FAISS (library, no server) | Would need custom persistence/metadata handling that Chroma provides out of the box; Chroma's `where` metadata filtering is used directly for doc_type routing (Doc 07 §3). |
| pgvector / a relational vector store | Introduces a relational DB the system otherwise doesn't use — pure overhead. |

## Consequences

**Positive:**
- One fewer service; zero network config; comfortably within the resource budget (Doc 04 §6).
- Swapping to client/server Chroma later is trivial — consumers depend on the `DocumentRetriever` port, not on Chroma directly (Doc 02 §1.1).

**Negative / trade-offs accepted:**
- Chroma shares the API process lifecycle and can't scale independently — acceptable for v1 (no horizontal-scale requirement); revisit only if a real scale need appears (YAGNI).
- `chromadb` must be imported only under `app/rag/` (Doc 11 §5) to keep the embedded store from leaking into other layers — enforced by the architecture test.

## References

Doc 04 §2.5, §6; Doc 07 §2–3; Doc 02 §1.1, §8; Doc 11 §5.

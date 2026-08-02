"""Document retriever (Doc 07 §3) — ``ChromaRetriever`` implementing ``DocumentRetriever``.

Intent-aware: reformulates the question (``app/prompts/rag_query.md``), filters by
``doc_type`` per intent, applies a cosine-distance threshold and returns
``DocEvidence``. Below-threshold chunks are dropped; zero survivors ⇒
``not_found`` (never pad with weak chunks — Doc 07 §3).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import chromadb

from app.models.evidence import Chunk, DocEvidence
from app.models.intent import DOC_RAG_INTENTS, Intent
from app.rag.doc_types import doc_types_for_intent
from app.rag.errors import IndexNotFoundError, ManifestMismatchError
from app.rag.query import reformulate_query
from app.repositories.ports import LLMClient, RetrievedChunk
from app.utils.config import Settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

_COLLECTION = "documents"
_MANIFEST = "manifest.json"


class ChromaRetriever:
    """Top-k semantic retrieval over the persisted ``documents`` collection.

    Satisfies the ``DocumentRetriever`` port via :meth:`retrieve`; the
    intent-aware entry point used by the agent is :meth:`retrieve_evidence`.
    """

    def __init__(self, settings: Settings, embedder: LLMClient, reformulator: LLMClient) -> None:
        self._settings = settings
        self._embedder = embedder
        self._reformulator = reformulator
        self._chroma_dir = Path(settings.chroma_dir)
        self._threshold = settings.doc_score_threshold
        self._top_k = settings.top_k_docs
        self._verify_manifest()
        self._collection = chromadb.PersistentClient(
            path=str(self._chroma_dir)
        ).get_or_create_collection(name=_COLLECTION, metadata={"hnsw:space": "cosine"})

    # -- startup guard (R8) -------------------------------------------------
    def _verify_manifest(self) -> None:
        manifest_path = self._chroma_dir / _MANIFEST
        if not manifest_path.exists():
            raise IndexNotFoundError(
                "índice de documentos não encontrado; rode 'make index-docs' antes de consultar."
            )
        manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))
        indexed_model = manifest.get("embedding_model")
        if indexed_model != self._settings.embedding_model:
            raise ManifestMismatchError(
                f"modelo de embedding divergente: o índice foi construído com "
                f"'{indexed_model}', mas a configuração usa '{self._settings.embedding_model}'. "
                "Reindexe com 'make index-docs'."
            )

    # -- port method --------------------------------------------------------
    def retrieve(self, query: str, top_k: int) -> list[RetrievedChunk]:
        """Return the ``top_k`` chunks most relevant to ``query`` (no doc_type filter)."""
        return [
            RetrievedChunk(
                text=c.text,
                metadata={
                    "source_file": c.source_file,
                    "doc_type": c.doc_type,
                    "section": c.section,
                },
                score=c.score,
            )
            for c in self._search(query, top_k, where=None)
        ]

    # -- intent-aware entry point ------------------------------------------
    def retrieve_evidence(self, question: str, intent: Intent) -> DocEvidence:
        """Reformulate, filter by intent, retrieve and return ``DocEvidence``.

        For non-document intents the branch does not run and **no** embedding or
        Chroma call is made (Doc 07 §5.3).
        """
        if intent.name not in DOC_RAG_INTENTS:
            return DocEvidence(not_found=True)
        query = reformulate_query(question, intent, self._reformulator)
        where = self._where_for(intent)
        chunks = self._search(query, self._top_k, where=where)
        return DocEvidence(chunks=chunks, query_used=query, not_found=not chunks)

    # -- internals ----------------------------------------------------------
    def _where_for(self, intent: Intent) -> dict[str, Any] | None:
        doc_types = doc_types_for_intent(intent.name)
        return {"doc_type": {"$in": doc_types}} if doc_types else None

    def _search(self, query: str, top_k: int, where: dict[str, Any] | None) -> list[Chunk]:
        embedding = self._embedder.embed([query])[0]
        result = self._collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        ids = result["ids"][0]
        documents = result["documents"][0]
        metadatas = result["metadatas"][0]
        distances = result["distances"][0]

        chunks: list[Chunk] = []
        for chunk_id, text, meta, distance in zip(
            ids, documents, metadatas, distances, strict=False
        ):
            if distance is None or distance > self._threshold:
                continue
            chunks.append(
                Chunk(
                    id=chunk_id,
                    text=text,
                    source_file=meta.get("source_file", ""),
                    doc_type=meta.get("doc_type", ""),
                    section=meta.get("section", ""),
                    score=float(distance),
                )
            )
        return chunks

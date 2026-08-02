"""Integration tests for the RAG indexer (real Chroma in a temp dir, fake embedder)."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from tests.fakes import FakeLLMClient

from app.rag.errors import ManifestMismatchError
from app.rag.indexer import DocumentIndexer
from app.rag.retriever import ChromaRetriever
from app.services.ingestion_service import IngestionService
from app.utils.config import Settings

_DOCS = Path("data/documents")


@pytest.mark.integration
def test_index_documents_is_idempotent(make_settings: Callable[..., Settings]) -> None:
    settings = make_settings()
    embedder = FakeLLMClient(embedding=[0.1, 0.2, 0.3])
    service = IngestionService()

    first = service.index_documents(_DOCS, embedder=embedder, settings=settings)
    assert len(first.indexed_files) == 6
    assert first.skipped_files == []
    assert first.total_chunks >= 6

    second = service.index_documents(_DOCS, embedder=embedder, settings=settings)
    assert second.indexed_files == []
    assert len(second.skipped_files) == 6
    assert second.total_chunks == 0


@pytest.mark.integration
def test_manifest_model_mismatch_aborts_retriever(
    make_settings: Callable[..., Settings],
) -> None:
    indexed = make_settings(embedding_model="embed-model-a")
    DocumentIndexer(indexed, FakeLLMClient()).index(_DOCS)

    queried = make_settings(embedding_model="embed-model-b")  # same Chroma dir, other model
    with pytest.raises(ManifestMismatchError):
        ChromaRetriever(queried, FakeLLMClient(), FakeLLMClient())

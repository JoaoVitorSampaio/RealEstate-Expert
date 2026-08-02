"""Integration tests for the intent-aware ChromaRetriever."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from tests.fakes import FakeLLMClient

from app.models.intent import Intent
from app.rag.indexer import DocumentIndexer
from app.rag.retriever import ChromaRetriever
from app.repositories.ports import DocumentRetriever
from app.utils.config import Settings

_DOCS = Path("data/documents")


@pytest.fixture
def indexed_retriever(make_settings: Callable[..., Settings]) -> ChromaRetriever:
    settings = make_settings()
    embedder = FakeLLMClient(embedding=[0.5, 0.5, 0.5])
    DocumentIndexer(settings, embedder).index(_DOCS)
    reformulator = FakeLLMClient(
        responses=["regras e limites do programa Minha Casa Minha Vida para financiamento"]
    )
    return ChromaRetriever(settings, embedder, reformulator)


@pytest.mark.integration
def test_chroma_retriever_satisfies_port(indexed_retriever: ChromaRetriever) -> None:
    assert isinstance(indexed_retriever, DocumentRetriever)


@pytest.mark.integration
def test_financing_intent_retrieves_from_financing_docs(
    indexed_retriever: ChromaRetriever,
) -> None:
    intent = Intent(name="financing_eligibility", slots={"program": "Minha Casa Minha Vida"})
    evidence = indexed_retriever.retrieve_evidence("Esse imóvel aceita o MCMV?", intent)

    assert not evidence.not_found
    assert len(evidence.chunks) >= 1
    assert all(c.doc_type == "financing" for c in evidence.chunks)
    assert {c.source_file for c in evidence.chunks} <= {"mcmv_regras.md", "sbpe_regras.md"}


@pytest.mark.integration
def test_non_document_intent_skips_chroma(make_settings: Callable[..., Settings]) -> None:
    settings = make_settings()
    DocumentIndexer(settings, FakeLLMClient(embedding=[0.1, 0.1, 0.1])).index(_DOCS)

    class _NoCall(FakeLLMClient):
        def complete(
            self, prompt: str, *, temperature: float = 0.0, max_tokens: int | None = None
        ) -> str:
            raise AssertionError("reformulation must not run for non-document intents")

        def embed(self, texts: list[str]) -> list[list[float]]:
            raise AssertionError("embedding must not run for non-document intents")

    retriever = ChromaRetriever(settings, _NoCall(), _NoCall())
    evidence = retriever.retrieve_evidence(
        "Tem algo perto da praia?", Intent(name="search_near_poi", slots={})
    )

    assert evidence.not_found
    assert evidence.chunks == []

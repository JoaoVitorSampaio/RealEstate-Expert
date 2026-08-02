"""Composition Root for FastAPI application (Doc 09 §2).

Wires ports to concrete adapters using Settings.
Rule: ONLY dependencies.py imports concrete adapters. Route handlers import
only ports, services, and schemas.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.llm.factory import create_embedding_client, create_llm_client
from app.rag.errors import IndexNotFoundError, ManifestMismatchError
from app.rag.retriever import ChromaRetriever
from app.repositories.memgraph import MemgraphRepository
from app.repositories.ports import DocumentRetriever, GraphRepository, LLMClient
from app.services.ask_service import AskService
from app.services.ingestion_service import IngestionService
from app.services.schema_service import SchemaService
from app.utils.config import Settings, get_settings


@lru_cache
def get_graph_repository() -> GraphRepository:
    """Return the process-wide MemgraphRepository singleton."""
    return MemgraphRepository(get_settings())


@lru_cache
def get_llm_client() -> LLMClient:
    """Return the process-wide main LLMClient strategy."""
    return create_llm_client(get_settings())


@lru_cache
def get_embedding_client() -> LLMClient:
    """Return the process-wide embedding LLMClient strategy."""
    return create_embedding_client(get_settings())


@lru_cache
def get_doc_retriever() -> DocumentRetriever | None:
    """Return the ChromaRetriever instance, or None if index does not exist yet."""
    settings = get_settings()
    llm = get_llm_client()
    embedder = get_embedding_client()
    try:
        return ChromaRetriever(settings, embedder, llm)
    except (IndexNotFoundError, ManifestMismatchError):
        return None


def get_schema_service(
    repo: Annotated[GraphRepository, Depends(get_graph_repository)],
) -> SchemaService:
    """Provide SchemaService wired with GraphRepository."""
    return SchemaService(repo)


def get_ask_service(
    repo: Annotated[GraphRepository, Depends(get_graph_repository)],
    llm: Annotated[LLMClient, Depends(get_llm_client)],
    doc_retriever: Annotated[DocumentRetriever | None, Depends(get_doc_retriever)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AskService:
    """Provide AskService wired with repository, llm, and doc_retriever."""
    return AskService(
        repository=repo,
        llm_client=llm,
        doc_retriever=doc_retriever,
        row_limit=settings.cypher_row_limit,
    )


def get_ingestion_service(
    repo: Annotated[GraphRepository, Depends(get_graph_repository)],
) -> IngestionService:
    """Provide IngestionService wired with GraphRepository."""
    return IngestionService(repo)

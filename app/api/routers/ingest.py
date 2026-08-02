"""Ingestion router for indexing documents and seeding knowledge graph (Doc 09 §1, §3)."""

from __future__ import annotations

import asyncio
import threading
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import (
    get_embedding_client,
    get_ingestion_service,
)
from app.api.errors import IngestionAlreadyRunningError
from app.repositories.ports import LLMClient
from app.schemas.ingest import IngestDocumentsResponse, IngestGraphResponse
from app.services.ingestion_service import IngestionService
from app.utils.config import Settings, get_settings

router = APIRouter(prefix="/ingest", tags=["Ingest"])

_ingest_lock = threading.Lock()


@router.post("/documents", response_model=IngestDocumentsResponse)
async def ingest_documents(
    ingestion_service: Annotated[IngestionService, Depends(get_ingestion_service)],
    embedder: Annotated[LLMClient, Depends(get_embedding_client)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> IngestDocumentsResponse:
    """Index document base into Chroma collection."""
    acquired = _ingest_lock.acquire(blocking=False)
    if not acquired:
        raise IngestionAlreadyRunningError()

    try:
        report = await asyncio.to_thread(
            ingestion_service.index_documents,
            documents_dir=Path("data/documents"),
            embedder=embedder,
            settings=settings,
        )
        return IngestDocumentsResponse(
            indexed_files=len(report.indexed_files),
            chunks=report.total_chunks,
            embedding_model=report.embedding_model,
            skipped=len(report.skipped_files),
        )
    finally:
        _ingest_lock.release()


@router.post("/graph", response_model=IngestGraphResponse)
async def ingest_graph(
    ingestion_service: Annotated[IngestionService, Depends(get_ingestion_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> IngestGraphResponse:
    """Seed knowledge graph from CSV files (dev convenience). Gated to ENV=dev."""
    if settings.env.lower() != "dev":
        raise HTTPException(
            status_code=403,
            detail="O endpoint /ingest/graph é permitido apenas no ambiente dev (ENV=dev).",
        )

    report = await asyncio.to_thread(
        ingestion_service.seed_graph,
        data_dir=Path("data/csv"),
    )
    return IngestGraphResponse(
        success=report.success,
        files_validated=report.files_validated,
        total_rows_validated=report.total_rows_validated,
        file_row_counts=report.file_row_counts,
        errors=report.errors,
    )

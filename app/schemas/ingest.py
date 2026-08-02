"""Ingest request and response schemas (Doc 09 §1, §6)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class IngestDocumentsResponse(BaseModel):
    """Response model for ``POST /ingest/documents``."""

    model_config = ConfigDict(frozen=True)

    indexed_files: int
    chunks: int
    embedding_model: str
    skipped: int = 0


class IngestGraphResponse(BaseModel):
    """Response model for ``POST /ingest/graph``."""

    model_config = ConfigDict(frozen=True)

    success: bool
    files_validated: int
    total_rows_validated: int
    file_row_counts: dict[str, int] = Field(default_factory=dict)
    errors: list[str] = Field(default_factory=list)

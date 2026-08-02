"""Unit tests for POST /ingest/documents and POST /ingest/graph endpoints (Doc 09 §5)."""

from __future__ import annotations

from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.api.dependencies import get_ingestion_service, get_settings
from app.api.main import create_app
from app.rag.indexer import IndexReport
from app.services.ingestion_service import IngestionReport
from app.utils.config import Settings


def test_ingest_documents_success() -> None:
    app = create_app()
    mock_ingestion = MagicMock()
    mock_ingestion.index_documents.return_value = IndexReport(
        indexed_files=["doc1.md", "doc2.md", "doc3.md", "doc4.md", "doc5.md"],
        skipped_files=[],
        total_chunks=25,
        embedding_model="text-embedding-3-small",
    )
    app.dependency_overrides[get_ingestion_service] = lambda: mock_ingestion

    client = TestClient(app)
    response = client.post("/ingest/documents")

    assert response.status_code == 200
    data = response.json()
    assert data["indexed_files"] == 5
    assert data["chunks"] == 25
    assert data["embedding_model"] == "text-embedding-3-small"


def test_ingest_graph_gated_dev() -> None:
    # Test in non-dev environment -> 403 Forbidden
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings(
        llm_provider="openai",
        llm_model="gpt-4o-mini",
        embedding_provider="openai",
        embedding_model="text-embedding-3-small",
        memgraph_uri="bolt://localhost:7687",
        chroma_dir=".chroma",
        env="prod",
    )

    client = TestClient(app)
    response = client.post("/ingest/graph")

    assert response.status_code == 403
    data = response.json()
    assert data["code"] == "forbidden"


def test_ingest_graph_success_dev() -> None:
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings(
        llm_provider="openai",
        llm_model="gpt-4o-mini",
        embedding_provider="openai",
        embedding_model="text-embedding-3-small",
        memgraph_uri="bolt://localhost:7687",
        chroma_dir=".chroma",
        env="dev",
    )
    mock_ingestion = MagicMock()
    mock_ingestion.seed_graph.return_value = IngestionReport(
        success=True,
        files_validated=22,
        total_rows_validated=1500,
        file_row_counts={"properties.csv": 45},
        errors=[],
    )
    app.dependency_overrides[get_ingestion_service] = lambda: mock_ingestion

    client = TestClient(app)
    response = client.post("/ingest/graph")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["files_validated"] == 22

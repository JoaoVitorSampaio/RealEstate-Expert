"""Unit and integrity tests for IngestionService (app/services/ingestion_service.py)."""

from pathlib import Path
import pytest

from app.services.ingestion_service import IngestionService


def test_validate_csv_files_success() -> None:
    data_dir = Path("data/csv")
    service = IngestionService()
    counts = service.validate_csv_files(data_dir)

    assert len(counts) == 22
    assert counts["cities.csv"] >= 1
    assert counts["neighborhoods.csv"] >= 8
    assert counts["properties.csv"] >= 40
    assert counts["amenities.csv"] >= 12
    assert counts["financing_programs.csv"] >= 2
    assert counts["banks.csv"] >= 2
    assert counts["profiles.csv"] >= 3


def test_validate_csv_files_nonexistent_directory() -> None:
    data_dir = Path("data/nonexistent_directory_12345")
    service = IngestionService()
    with pytest.raises(ValueError, match="does not exist"):
        service.validate_csv_files(data_dir)


def test_seed_graph_report() -> None:
    data_dir = Path("data/csv")
    service = IngestionService()
    report = service.seed_graph(data_dir)

    assert report.success is True
    assert report.files_validated == 22
    assert report.total_rows_validated > 500
    assert len(report.errors) == 0

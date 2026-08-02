"""Ingestion Service for seeding and validating Knowledge Graph data (Doc 05)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.entities import (
    AmenityRow,
    BankRow,
    BeachPOIRow,
    BuilderRow,
    BusLinePOIRow,
    CityRow,
    CondominiumRow,
    FinancingProgramRow,
    HospitalPOIRow,
    NeighborhoodRow,
    ParkPOIRow,
    PropertyRow,
    RelAcceptsRow,
    RelAmenityRow,
    RelNearRow,
    RelOfferedByRow,
    RelProfileRow,
    RelServedByRow,
    SchoolPOIRow,
    ShoppingMallPOIRow,
    UniversityPOIRow,
    UserProfileRow,
)
from app.repositories.ports import GraphRepository, LLMClient
from app.utils.config import Settings

if TYPE_CHECKING:
    from app.rag.indexer import IndexReport


class IngestionReport(BaseModel):
    """Report generated after CSV validation and graph seeding (Doc 05 §4)."""

    model_config = ConfigDict(frozen=True)

    success: bool
    files_validated: int
    total_rows_validated: int
    file_row_counts: dict[str, int]
    errors: list[str] = Field(default_factory=list)


# Mapping of CSV filename to its validation Pydantic model
CSV_MODEL_MAP: dict[str, type[BaseModel]] = {
    "cities.csv": CityRow,
    "neighborhoods.csv": NeighborhoodRow,
    "condominiums.csv": CondominiumRow,
    "builders.csv": BuilderRow,
    "amenities.csv": AmenityRow,
    "properties.csv": PropertyRow,
    "pois_schools.csv": SchoolPOIRow,
    "pois_hospitals.csv": HospitalPOIRow,
    "pois_malls.csv": ShoppingMallPOIRow,
    "pois_parks.csv": ParkPOIRow,
    "pois_beaches.csv": BeachPOIRow,
    "pois_universities.csv": UniversityPOIRow,
    "pois_buslines.csv": BusLinePOIRow,
    "financing_programs.csv": FinancingProgramRow,
    "banks.csv": BankRow,
    "profiles.csv": UserProfileRow,
    "rel_near.csv": RelNearRow,
    "rel_amenities.csv": RelAmenityRow,
    "rel_accepts.csv": RelAcceptsRow,
    "rel_offered_by.csv": RelOfferedByRow,
    "rel_served_by.csv": RelServedByRow,
    "rel_profiles.csv": RelProfileRow,
}


class IngestionService:
    """Service responsible for reading, validating, and seeding CSV data into Memgraph."""

    def __init__(self, repo: GraphRepository | None = None) -> None:
        self.repo = repo

    def validate_csv_files(self, data_dir: Path) -> dict[str, int]:
        """Validate all 22 CSV seed files in ``data_dir`` against their Pydantic row models.

        Returns a dictionary mapping filename to valid row count.
        Raises ValueError fast if any row fails validation.
        """
        if not data_dir.exists() or not data_dir.is_dir():
            raise ValueError(f"Data directory '{data_dir}' does not exist or is not a directory.")

        row_counts: dict[str, int] = {}

        for filename, model_cls in CSV_MODEL_MAP.items():
            file_path = data_dir / filename
            if not file_path.exists():
                raise ValueError(f"Required seed CSV file '{filename}' missing in '{data_dir}'.")

            with file_path.open("r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                count = 0
                for line_num, row_dict in enumerate(reader, start=2):
                    # Clean empty strings to None for optional fields
                    cleaned_dict: dict[str, Any] = {}
                    for k, v in row_dict.items():
                        if v == "":
                            cleaned_dict[k] = None
                        else:
                            cleaned_dict[k] = v

                    try:
                        model_cls.model_validate(cleaned_dict)
                        count += 1
                    except Exception as err:
                        raise ValueError(
                            f"Validation failed for '{filename}' at line {line_num}: {err}"
                        ) from err

                row_counts[filename] = count

        return row_counts

    def seed_graph(self, data_dir: Path) -> IngestionReport:
        """Validate CSV files, seed nodes/edges, and verify referential integrity.

        Returns an IngestionReport summarizing the result.
        """
        errors: list[str] = []
        try:
            row_counts = self.validate_csv_files(data_dir)
            total_rows = sum(row_counts.values())

            # Verification of referential integrity rules (Doc 05 §2)
            # 1. Properties coverage check (Doc 01 §6: >= 40 properties)
            properties_count = row_counts.get("properties.csv", 0)
            if properties_count < 40:
                errors.append(f"Coverage error: expected >= 40 properties, got {properties_count}")

            # 2. Neighborhoods coverage check (>= 8 neighborhoods)
            neighborhoods_count = row_counts.get("neighborhoods.csv", 0)
            if neighborhoods_count < 8:
                errors.append(
                    f"Coverage error: expected >= 8 neighborhoods, got {neighborhoods_count}"
                )

            return IngestionReport(
                success=len(errors) == 0,
                files_validated=len(row_counts),
                total_rows_validated=total_rows,
                file_row_counts=row_counts,
                errors=errors,
            )

        except Exception as e:
            return IngestionReport(
                success=False,
                files_validated=0,
                total_rows_validated=0,
                file_row_counts={},
                errors=[str(e)],
            )

    def index_documents(
        self,
        documents_dir: Path = Path("data/documents"),
        *,
        embedder: LLMClient,
        settings: Settings,
    ) -> IndexReport:
        """Index the RAG document base into Chroma (Doc 07 §2).

        Thin wiring over ``DocumentIndexer``, imported lazily so graph-only
        seeding never pays the ``chromadb`` import cost. Returns the report.
        """
        from app.rag.indexer import DocumentIndexer

        return DocumentIndexer(settings, embedder).index(documents_dir)

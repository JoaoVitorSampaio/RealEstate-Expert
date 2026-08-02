"""Unit tests for SchemaService (app/services/schema_service.py)."""

from __future__ import annotations

from unittest.mock import MagicMock

from app.repositories.ports import GraphRepository, GraphSchema
from app.services.schema_service import SchemaService


def test_schema_service_caches_schema():
    """Verify SchemaService caches fetch_schema results across multiple calls."""
    mock_repo = MagicMock(spec=GraphRepository)
    sample_schema = GraphSchema(
        labels=["Property", "Neighborhood"],
        relationship_types=["LOCATED_IN"],
        property_keys=["name", "price"],
    )
    mock_repo.fetch_schema.return_value = sample_schema

    service = SchemaService(repository=mock_repo)

    # First call triggers repository.fetch_schema
    schema1 = service.get_schema()
    assert schema1 == sample_schema
    assert mock_repo.fetch_schema.call_count == 1

    # Second call returns cached schema without calling fetch_schema again
    schema2 = service.get_schema()
    assert schema2 == sample_schema
    assert mock_repo.fetch_schema.call_count == 1


def test_schema_service_force_reload():
    """Verify force_reload=True re-fetches schema from repository."""
    mock_repo = MagicMock(spec=GraphRepository)
    schema_v1 = GraphSchema(labels=["Property"], relationship_types=[], property_keys=["id"])
    schema_v2 = GraphSchema(
        labels=["Property", "Neighborhood"], relationship_types=["LOCATED_IN"], property_keys=["id"]
    )
    mock_repo.fetch_schema.side_effect = [schema_v1, schema_v2]

    service = SchemaService(repository=mock_repo)

    s1 = service.get_schema()
    assert s1.labels == ["Property"]
    assert mock_repo.fetch_schema.call_count == 1

    # Force reload updates cache with new schema
    s2 = service.get_schema(force_reload=True)
    assert s2.labels == ["Property", "Neighborhood"]
    assert mock_repo.fetch_schema.call_count == 2


def test_schema_service_clear_cache():
    """Verify clear_cache forces next get_schema call to re-fetch."""
    mock_repo = MagicMock(spec=GraphRepository)
    sample_schema = GraphSchema(labels=["Property"], relationship_types=[], property_keys=[])
    mock_repo.fetch_schema.return_value = sample_schema

    service = SchemaService(repository=mock_repo)
    service.get_schema()
    assert mock_repo.fetch_schema.call_count == 1

    service.clear_cache()
    service.get_schema()
    assert mock_repo.fetch_schema.call_count == 2

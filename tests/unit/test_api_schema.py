"""Unit tests for GET /graph/schema endpoint (Doc 09 §5)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.api.dependencies import get_graph_repository
from app.api.main import create_app
from app.repositories.ports import GraphSchema
from tests.fakes import FakeGraphRepository


def test_get_schema_success() -> None:
    app = create_app()
    expected_schema = GraphSchema(
        labels=["Property", "Neighborhood"],
        relationship_types=["NEAR", "IN_NEIGHBORHOOD"],
        property_keys=["id", "name", "price"],
    )
    fake_repo = FakeGraphRepository(schema=expected_schema)
    app.dependency_overrides[get_graph_repository] = lambda: fake_repo

    client = TestClient(app)
    response = client.get("/graph/schema")

    assert response.status_code == 200
    data = response.json()
    assert data["labels"] == ["Property", "Neighborhood"]
    assert data["relationship_types"] == ["NEAR", "IN_NEIGHBORHOOD"]
    assert data["property_keys"] == ["id", "name", "price"]

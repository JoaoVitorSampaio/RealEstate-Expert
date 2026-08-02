"""Unit tests for GET /health endpoint (Doc 09 §5)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.api.dependencies import get_graph_repository
from app.api.main import create_app
from tests.fakes import FakeGraphRepository


def test_health_ok() -> None:
    app = create_app()
    fake_repo = FakeGraphRepository(rows=[{"alive": 1}])
    app.dependency_overrides[get_graph_repository] = lambda: fake_repo

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["memgraph"] is True
    assert "X-Correlation-Id" in response.headers


def test_health_degraded_when_graph_fails() -> None:
    class BrokenRepo(FakeGraphRepository):
        def execute_read(self, cypher: str, params: None = None) -> list[dict]:
            raise ConnectionError("Memgraph down")

    app = create_app()
    app.dependency_overrides[get_graph_repository] = lambda: BrokenRepo()

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "degraded"
    assert data["memgraph"] is False

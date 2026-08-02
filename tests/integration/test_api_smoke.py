"""End-to-end API smoke test with test client (Doc 09 §7)."""

from __future__ import annotations

from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.api.dependencies import get_ask_service, get_graph_repository
from app.api.main import create_app
from app.models.evidence import GroundedAnswer
from app.repositories.ports import GraphSchema
from tests.fakes import FakeGraphRepository


def test_api_smoke_workflow() -> None:
    app = create_app()

    fake_repo = FakeGraphRepository(
        rows=[{"alive": 1}],
        schema=GraphSchema(labels=["Property"], relationship_types=["NEAR"], property_keys=["price"]),
    )
    mock_ask_service = MagicMock()
    mock_ask_service.ask.return_value = GroundedAnswer(
        text="Apartamento disponível perto da UFPB por R$ 250.000.",
        entities_used=["Property: prop-1"],
        relationships_used=["prop-1 NEAR UFPB"],
        graph_paths=["Property -> NEAR -> University"],
        confidence="Alto",
        confidence_reason="Busca direta",
        sources=[],
    )

    app.dependency_overrides[get_graph_repository] = lambda: fake_repo
    app.dependency_overrides[get_ask_service] = lambda: mock_ask_service

    client = TestClient(app)

    # 1. Health check
    h_resp = client.get("/health")
    assert h_resp.status_code == 200
    assert h_resp.json()["status"] == "ok"

    # 2. Schema check
    s_resp = client.get("/graph/schema")
    assert s_resp.status_code == 200
    assert s_resp.json()["labels"] == ["Property"]

    # 3. Ask check
    a_resp = client.post("/ask", json={"question": "Quais imóveis perto da UFPB por até 300k?"})
    assert a_resp.status_code == 200
    assert "Apartamento disponível" in a_resp.json()["answer"]
    assert a_resp.headers["X-Correlation-Id"] is not None

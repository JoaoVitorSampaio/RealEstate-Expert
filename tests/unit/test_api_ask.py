"""Unit tests for POST /ask endpoint (Doc 09 §5)."""

from __future__ import annotations

from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.api.dependencies import get_ask_service
from app.api.main import create_app
from app.models.evidence import GroundedAnswer, Trace


def test_ask_success() -> None:
    app = create_app()
    mock_ask_service = MagicMock()
    mock_ask_service.ask.return_value = GroundedAnswer(
        text="Encontrei 2 apartamentos perto da UFPB.",
        entities_used=["Property: prop-1"],
        relationships_used=["prop-1 NEAR UFPB"],
        graph_paths=["Property -> NEAR -> University"],
        confidence="Alto",
        confidence_reason="Grafo completo",
        sources=[],
        trace=Trace(
            intent_classified="search_near_poi",
            slots={"poi_name": "UFPB"},
            cypher_executed="MATCH (p:Property)-[:NEAR]->(u:University) RETURN p, u",
            entities_count=1,
            confidence="Alto",
            validation_verdict="PASSED",
        ),
    )
    app.dependency_overrides[get_ask_service] = lambda: mock_ask_service

    client = TestClient(app)
    response = client.post("/ask", json={"question": "Quais imóveis perto da UFPB?"})

    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Encontrei 2 apartamentos perto da UFPB."
    assert data["confidence"] == "Alto"
    assert data["trace"]["intent_classified"] == "search_near_poi"
    assert "X-Correlation-Id" in response.headers


def test_ask_validation_error_short_question() -> None:
    app = create_app()
    client = TestClient(app)
    response = client.post("/ask", json={"question": "oi"})

    assert response.status_code == 422
    data = response.json()
    assert data["code"] == "validation_error"


def test_ask_invalid_profile() -> None:
    app = create_app()
    client = TestClient(app)
    response = client.post(
        "/ask", json={"question": "Casas em Tambaú", "profile_id": "non_existent_profile"}
    )

    assert response.status_code == 404
    data = response.json()
    assert data["code"] == "profile_not_found"

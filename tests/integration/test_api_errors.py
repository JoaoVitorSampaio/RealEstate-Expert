"""Integration test for the 6 API error mappings (Doc 09 §4, AC-6).

Verifies that domain exceptions map cleanly to HTTP status codes and RFC 7807 ErrorResponse envelopes.
"""

from __future__ import annotations

from unittest.mock import MagicMock

from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.api.dependencies import get_ask_service
from app.api.errors import GraphUnavailableError, RateLimitExceededError
from app.api.main import create_app
from app.llm.errors import LLMProviderError
from app.rag.errors import IndexNotFoundError, ManifestMismatchError

router = APIRouter()


@router.get("/test-error/index-not-found")
async def trigger_index_not_found() -> None:
    raise IndexNotFoundError("Índice de documentos não encontrado.")


@router.get("/test-error/manifest-mismatch")
async def trigger_manifest_mismatch() -> None:
    raise ManifestMismatchError("Modelo de embedding divergente.")


@router.get("/test-error/llm-provider")
async def trigger_llm_provider() -> None:
    raise LLMProviderError("Falha na API OpenAI", provider="openai")


@router.get("/test-error/graph-unavailable")
async def trigger_graph_unavailable() -> None:
    raise GraphUnavailableError("Memgraph indisponível.")


@router.get("/test-error/rate-limit")
async def trigger_rate_limit() -> None:
    raise RateLimitExceededError()


def test_api_6_error_mappings() -> None:
    app = create_app()
    app.include_router(router)
    client = TestClient(app)

    # 1. 422 validation_error
    resp = client.post("/ask", json={"question": "a"})
    assert resp.status_code == 422
    assert resp.json()["code"] == "validation_error"

    # 2. 404 profile_not_found
    resp = client.post(
        "/ask", json={"question": "Casas em Manaíra", "profile_id": "profile_invalido"}
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == "profile_not_found"

    # 2b. 404 index_not_found
    resp = client.get("/test-error/index-not-found")
    assert resp.status_code == 404
    assert resp.json()["code"] == "index_not_found"

    # 3. 409 manifest_mismatch
    resp = client.get("/test-error/manifest-mismatch")
    assert resp.status_code == 409
    assert resp.json()["code"] == "manifest_mismatch"

    # 4. 429 rate_limit_exceeded
    resp = client.get("/test-error/rate-limit")
    assert resp.status_code == 429
    assert resp.json()["code"] == "rate_limit_exceeded"

    # 5. 502 llm_provider_error
    resp = client.get("/test-error/llm-provider")
    assert resp.status_code == 502
    assert resp.json()["code"] == "llm_provider_error"

    # 6. 503 graph_unavailable
    resp = client.get("/test-error/graph-unavailable")
    assert resp.status_code == 503
    assert resp.json()["code"] == "graph_unavailable"

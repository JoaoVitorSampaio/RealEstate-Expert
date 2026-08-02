"""Unit tests for app/ui/api_client.py (Doc 10)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from app.ui.api_client import APIClient, APIClientError


def test_api_client_health_success() -> None:
    client = APIClient(base_url="http://testserver")
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"status": "ok", "memgraph": True}

    with patch("httpx.Client.get", return_value=mock_resp):
        res = client.health()
        assert res["status"] == "ok"
        assert res["memgraph"] is True


def test_api_client_ask_success() -> None:
    client = APIClient(base_url="http://testserver")
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "answer": "Apartamento perto da UFPB",
        "confidence": "Alto",
        "confidence_reason": "Direct match",
    }

    with patch("httpx.Client.post", return_value=mock_resp) as mock_post:
        res = client.ask("Quais imóveis na UFPB?", profile_id="user-ana")
        assert res["answer"] == "Apartamento perto da UFPB"
        mock_post.assert_called_once_with(
            "/ask", json={"question": "Quais imóveis na UFPB?", "profile_id": "user-ana"}
        )


def test_api_client_ask_error_raises_apiclienterror() -> None:
    client = APIClient(base_url="http://testserver")
    mock_resp = MagicMock()
    mock_resp.status_code = 404
    mock_resp.json.return_value = {"code": "profile_not_found", "detail": "Perfil não existe"}
    mock_resp.text = '{"code": "profile_not_found", "detail": "Perfil não existe"}'

    with patch("httpx.Client.post", return_value=mock_resp):
        with pytest.raises(APIClientError) as exc_info:
            client.ask("Imóveis", profile_id="invalid")
        assert "Perfil não existe" in str(exc_info.value)

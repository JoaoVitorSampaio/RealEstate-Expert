"""HTTP client wrapper for Streamlit UI to communicate with FastAPI backend (Doc 10 §1).

The UI speaks to the backend exclusively over HTTP using this client.
No direct imports from backend application modules.
"""

from __future__ import annotations

import os
from typing import Any

import httpx


class APIClientError(Exception):
    """Exception raised when API request fails."""

    def __init__(self, message: str, status_code: int | None = None, detail: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.detail = detail or message


class APIClient:
    """HTTP client for RealEstate Expert API."""

    def __init__(self, base_url: str | None = None, timeout: float = 60.0) -> None:
        self.base_url = (base_url or os.environ.get("API_BASE_URL", "http://localhost:8000")).rstrip("/")
        self.timeout = timeout

    def _client(self) -> httpx.Client:
        return httpx.Client(base_url=self.base_url, timeout=self.timeout)

    def health(self) -> dict[str, Any]:
        """Check system health status (GET /health)."""
        try:
            with self._client() as client:
                response = client.get("/health")
                if response.status_code == 200:
                    return response.json()
                return {"status": "degraded", "memgraph": False}
        except Exception as err:
            return {"status": "down", "memgraph": False, "error": str(err)}

    def get_schema(self) -> dict[str, Any]:
        """Fetch introspected graph schema (GET /graph/schema)."""
        try:
            with self._client() as client:
                response = client.get("/graph/schema")
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as err:
            detail = self._extract_detail(err.response)
            raise APIClientError(detail, status_code=err.response.status_code, detail=detail) from err
        except Exception as err:
            raise APIClientError(f"Erro ao conectar com a API: {err}") from err

    def ask(self, question: str, profile_id: str | None = None) -> dict[str, Any]:
        """Submit user question to Expert Agent (POST /ask)."""
        payload: dict[str, Any] = {"question": question}
        if profile_id and profile_id != "— nenhum —":
            payload["profile_id"] = profile_id

        try:
            with self._client() as client:
                response = client.post("/ask", json=payload)
                if response.status_code != 200:
                    detail = self._extract_detail(response)
                    raise APIClientError(detail, status_code=response.status_code, detail=detail)
                return response.json()
        except APIClientError:
            raise
        except Exception as err:
            raise APIClientError(f"Não foi possível obter resposta da API: {err}") from err

    def ingest_documents(self) -> dict[str, Any]:
        """Trigger document base reindexing (POST /ingest/documents)."""
        try:
            with self._client() as client:
                response = client.post("/ingest/documents")
                if response.status_code != 200:
                    detail = self._extract_detail(response)
                    raise APIClientError(detail, status_code=response.status_code, detail=detail)
                return response.json()
        except APIClientError:
            raise
        except Exception as err:
            raise APIClientError(f"Erro ao iniciar reindexação: {err}") from err

    @staticmethod
    def _extract_detail(response: httpx.Response) -> str:
        try:
            data = response.json()
            if isinstance(data, dict):
                return data.get("detail") or data.get("message") or response.text
        except Exception:
            pass
        return response.text or f"Erro HTTP {response.status_code}"

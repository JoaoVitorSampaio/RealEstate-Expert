"""In-memory fakes for the data-access ports (Doc 11 §4).

These let every lane build and unit-test against a port + fake without the
concrete adapter existing yet. Phase 11 extends them and adds the shared
contract test that also runs against the real adapters.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from app.repositories.ports import GraphRow, GraphSchema, RetrievedChunk

__all__ = ["FakeDocumentRetriever", "FakeGraphRepository", "FakeLLMClient"]


class FakeLLMClient:
    """Scripted ``LLMClient``: returns canned completions and records prompts."""

    def __init__(
        self,
        responses: list[str] | None = None,
        embedding: list[float] | None = None,
    ) -> None:
        self._responses = list(responses or [])
        self._embedding = list(embedding or [0.0, 0.0, 0.0])
        self.calls = 0
        self.prompts: list[str] = []

    def complete(
        self, prompt: str, *, temperature: float = 0.0, max_tokens: int | None = None
    ) -> str:
        self.prompts.append(prompt)
        response = self._responses[self.calls] if self.calls < len(self._responses) else ""
        self.calls += 1
        return response

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [list(self._embedding) for _ in texts]


class FakeGraphRepository:
    """``GraphRepository`` returning canned rows/schema and recording queries."""

    def __init__(
        self,
        rows: list[GraphRow] | None = None,
        schema: GraphSchema | None = None,
    ) -> None:
        self._rows = list(rows or [])
        self._schema = schema or GraphSchema(labels=[], relationship_types=[], property_keys=[])
        self.executed: list[tuple[str, dict[str, Any]]] = []

    def execute_read(self, cypher: str, params: Mapping[str, Any] | None = None) -> list[GraphRow]:
        self.executed.append((cypher, dict(params or {})))
        return list(self._rows)

    def fetch_schema(self) -> GraphSchema:
        return self._schema


class FakeDocumentRetriever:
    """``DocumentRetriever`` returning canned chunks and recording queries."""

    def __init__(self, chunks: list[RetrievedChunk] | None = None) -> None:
        self._chunks = list(chunks or [])
        self.queries: list[tuple[str, int]] = []

    def retrieve(self, query: str, top_k: int) -> list[RetrievedChunk]:
        self.queries.append((query, top_k))
        return list(self._chunks[:top_k])

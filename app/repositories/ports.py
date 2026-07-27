"""Ports (interfaces) for the outer-ring adapters — the DIP seam (Doc 02 §1.1).

Application code (services, LangGraph nodes) depends only on these Protocols;
concrete adapters live in the outer ring and are wired in the composition root
(``app/api/dependencies.py``). **No vendor SDK is imported here.**

Deferred: the ``EvidenceSource`` port (Doc 02 §1.1, ADR-005) is intentionally
not defined yet — its ``retrieve(question, intent) -> Evidence`` signature
depends on the ``Intent`` (Doc 06 §2) and ``Evidence`` (Doc 08) types that are
introduced in later phases. Defining it now would require inventing those types.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict

GraphRow = dict[str, Any]
"""A single Cypher result row: column name -> value."""


class GraphSchema(BaseModel):
    """Introspected graph schema for ``GET /graph/schema`` (Doc 02 §5, Doc 03 §9)."""

    model_config = ConfigDict(frozen=True)

    labels: list[str]
    relationship_types: list[str]
    property_keys: list[str]


class RetrievedChunk(BaseModel):
    """A document chunk returned by semantic retrieval (Doc 02 §3)."""

    model_config = ConfigDict(frozen=True)

    text: str
    metadata: dict[str, Any]
    score: float


@runtime_checkable
class GraphRepository(Protocol):
    """Read-only access to the knowledge graph (concrete: ``MemgraphRepository``)."""

    def execute_read(self, cypher: str, params: Mapping[str, Any] | None = None) -> list[GraphRow]:
        """Run a validated read-only Cypher query and return its rows."""
        ...

    def fetch_schema(self) -> GraphSchema:
        """Return the graph's labels, relationship types and property keys."""
        ...


@runtime_checkable
class DocumentRetriever(Protocol):
    """Top-k semantic retrieval over the document base (concrete: ``ChromaRetriever``)."""

    def retrieve(self, query: str, top_k: int) -> list[RetrievedChunk]:
        """Return the ``top_k`` chunks most relevant to ``query``."""
        ...


@runtime_checkable
class LLMClient(Protocol):
    """Provider-agnostic LLM access (concrete: OpenAI/Gemini/Anthropic/Ollama)."""

    def complete(
        self, prompt: str, *, temperature: float = 0.0, max_tokens: int | None = None
    ) -> str:
        """Return the model's completion for ``prompt``."""
        ...

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one embedding vector per input text."""
        ...

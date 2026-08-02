"""Graph evidence model produced by the GraphRAG retriever (Doc 06 §4).

``GraphEvidence`` is the authoritative-source payload the Context Builder (Doc 06
§6) turns into the grounding block. Entities carry an optional ``score`` set by
the ranker (Doc 06 §5).
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Entity(BaseModel):
    """A graph node cited as evidence (``E#`` in the context block)."""

    model_config = ConfigDict(frozen=True)

    label: str
    key: str
    properties: dict[str, Any] = Field(default_factory=dict)
    score: float | None = None


class Relationship(BaseModel):
    """A graph relationship cited as evidence (``R#`` in the context block)."""

    model_config = ConfigDict(frozen=True)

    type: str
    from_key: str
    to_key: str
    properties: dict[str, Any] = Field(default_factory=dict)


class GraphEvidence(BaseModel):
    """Serialized result of a graph traversal (Doc 06 §4)."""

    model_config = ConfigDict(frozen=True)

    cypher_executed: str
    params: dict[str, Any] = Field(default_factory=dict)
    entities: list[Entity] = Field(default_factory=list)
    relationships: list[Relationship] = Field(default_factory=list)
    paths: list[list[str]] = Field(default_factory=list)
    row_count: int = 0
    not_found: bool = False
    not_found_reason: str | None = None

"""Evidence and grounding models produced by GraphRAG/RAG retrievers (Doc 06 §4, Doc 08 §3).

Defines ``Entity``, ``Relationship``, ``GraphEvidence``, ``DocChunk``, ``DocEvidence``,
``Trace``, and ``GroundedAnswer``.
"""

from __future__ import annotations

from typing import Any, Literal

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


# ---------------------------------------------------------------------------
# Document evidence
# ---------------------------------------------------------------------------


class DocChunk(BaseModel):
    """A document chunk cited as evidence (``D#`` in the context block)."""

    model_config = ConfigDict(frozen=True)

    id: str = "D1"
    text: str
    doc_type: str = "general"
    source_file: str = ""
    section: str = ""  # heading breadcrumb from Phase 8 chunking
    score: float = 0.0


# Backward-compatible alias so Phase 8 imports (``from … import Chunk``) keep working.
Chunk = DocChunk


class DocEvidence(BaseModel):
    """Retrieved document chunks payload (Doc 07 §3-4).

    ``not_found`` is true when the intent has no document branch or when every
    candidate chunk fell below the similarity threshold (weak chunks are dropped,
    never padded — Doc 07 §3).
    """

    model_config = ConfigDict(frozen=True)

    chunks: list[DocChunk] = Field(default_factory=list)
    query_used: str = ""  # reformulated query from Phase 8 retriever
    not_found: bool = False
    not_found_reason: str | None = None


# ---------------------------------------------------------------------------
# Grounded answer
# ---------------------------------------------------------------------------


class Trace(BaseModel):
    """Execution trace metadata for transparency UI panel (Doc 06 §7)."""

    model_config = ConfigDict(frozen=True)

    intent_classified: str = "general_search"
    slots: dict[str, Any] = Field(default_factory=dict)
    cypher_executed: str = ""
    cypher_params: dict[str, Any] = Field(default_factory=dict)
    entities_count: int = 0
    doc_chunks_count: int = 0
    confidence: Literal["Alto", "Médio", "Baixo"] = "Baixo"
    validation_verdict: str = "PASSED"


class GroundedAnswer(BaseModel):
    """Parsed structured answer produced by the Expert Agent (Doc 08 §3)."""

    model_config = ConfigDict(frozen=True)

    text: str
    entities_used: list[str] = Field(default_factory=list)
    relationships_used: list[str] = Field(default_factory=list)
    graph_paths: list[str] = Field(default_factory=list)
    confidence: Literal["Alto", "Médio", "Baixo"] = "Baixo"
    confidence_reason: str = ""
    sources: list[str] = Field(default_factory=list)
    trace: Trace | None = None

"""Ask request and response schemas (Doc 09 §1, §6).

Maps request payload and serializes GroundedAnswer for ``POST /ask``.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class AskRequest(BaseModel):
    """Request body for ``POST /ask``."""

    model_config = ConfigDict(frozen=True)

    question: str = Field(..., min_length=3, max_length=500, description="Pergunta do usuário")
    profile_id: str | None = Field(default=None, description="ID opcional do perfil do usuário")


class TraceSchema(BaseModel):
    """Trace details in ``AskResponse``."""

    model_config = ConfigDict(frozen=True)

    intent_classified: str = "general_search"
    slots: dict[str, Any] = Field(default_factory=dict)
    cypher_executed: str = ""
    cypher_params: dict[str, Any] = Field(default_factory=dict)
    entities_count: int = 0
    doc_chunks_count: int = 0
    confidence: Literal["Alto", "Médio", "Baixo"] = "Baixo"
    validation_verdict: str = "PASSED"


class AskResponse(BaseModel):
    """Response body for ``POST /ask`` (serialization of GroundedAnswer)."""

    model_config = ConfigDict(frozen=True)

    answer: str
    entities_used: list[str] = Field(default_factory=list)
    relationships_used: list[str] = Field(default_factory=list)
    graph_paths: list[str] = Field(default_factory=list)
    confidence: Literal["Alto", "Médio", "Baixo"] = "Baixo"
    confidence_reason: str = ""
    sources: list[str] = Field(default_factory=list)
    trace: TraceSchema | None = None

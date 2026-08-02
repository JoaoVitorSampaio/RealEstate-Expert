"""ExpertState payload carried across LangGraph workflow nodes (Doc 02 §3, Doc 08)."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.models.evidence import DocEvidence, GraphEvidence, GroundedAnswer
from app.models.intent import Intent


class ExpertState(BaseModel):
    """Workflow state model carried between LangGraph nodes."""

    question: str
    intent: Intent | None = None
    graph_evidence: GraphEvidence | None = None
    doc_evidence: DocEvidence | None = None
    merged_context: str | None = None
    draft_answer: str | None = None
    answer: GroundedAnswer | None = None
    retry_count: int = 0
    errors: list[str] = Field(default_factory=list)

"""Intent taxonomy and slot model (Doc 06 §2).

The intent node classifies a question into one ``IntentName`` and extracts a
free ``slots`` mapping; the GraphRAG pipeline routes on ``name`` and the
templates read from ``slots``.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

IntentName = Literal[
    "search_near_poi",
    "family_recommendation",
    "investment_analysis",
    "financing_eligibility",
    "pet_friendly_search",
    "commute_recommendation",
    "profile_recommendation",
    "neighborhood_info",
    "legal_question",
    "general_search",
]

# Intents whose pipeline also fetches complementary documents (Doc 06 §2 table,
# AI_ENGINEERING §5). The graph branch always runs; this gates the doc branch.
DOC_RAG_INTENTS: frozenset[IntentName] = frozenset(
    {
        "investment_analysis",
        "financing_eligibility",
        "legal_question",
        "profile_recommendation",
    }
)


class Intent(BaseModel):
    """A classified question: one intent name plus its extracted slots."""

    model_config = ConfigDict(frozen=True)

    name: IntentName
    slots: dict[str, Any] = Field(default_factory=dict)

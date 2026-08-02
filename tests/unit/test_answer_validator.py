"""Unit tests for answer_validator_node (app/agents/nodes/answer_validator.py)."""

from __future__ import annotations

from app.agents.nodes.answer_validator import answer_validator_node
from app.agents.state import ExpertState
from app.models.evidence import Entity, GraphEvidence, GroundedAnswer, Relationship


def test_validator_passes_valid_answer():
    """Verify answer_validator_node accepts a compliant answer."""
    g_ev = GraphEvidence(
        cypher_executed="MATCH (n) ...",
        entities=[
            Entity(label="Property", key="prop-001", properties={"name": "Apto Altiplano"}),
            Entity(label="Neighborhood", key="Altiplano", properties={}),
        ],
        relationships=[Relationship(type="LOCATED_IN", from_key="prop-001", to_key="Altiplano")],
        row_count=1,
    )
    ans = GroundedAnswer(
        text="O imóvel Apto Altiplano fica no bairro Altiplano.",
        entities_used=["[E1] Property prop-001", "[E2] Neighborhood Altiplano"],
        relationships_used=["[R1] LOCATED_IN"],
        confidence="Alto",
    )
    merged_ctx = "[E1] Property prop-001\n[E2] Neighborhood Altiplano\n[R1] LOCATED_IN"

    state = ExpertState(
        question="Onde fica o ap?", graph_evidence=g_ev, merged_context=merged_ctx, answer=ans
    )
    res_state = answer_validator_node(state)

    assert res_state.answer is not None
    assert res_state.answer.confidence == "Alto"
    assert not res_state.errors


def test_validator_downgrades_confidence_when_unjustified():
    """Verify validator downgrades stated confidence if rubric demands Médio."""
    g_ev = GraphEvidence(
        cypher_executed="MATCH (n) ...",
        entities=[Entity(label="Property", key="prop-001", properties={"name": "Apto"})],
        relationships=[Relationship(type="LOCATED_IN", from_key="prop-001", to_key="Altiplano")],
        row_count=1,
    )
    ans = GroundedAnswer(
        text="O imóvel Apto possui 1 quarto no bairro Altiplano.",
        entities_used=["[E1] Property prop-001"],
        relationships_used=["[R1] LOCATED_IN"],
        confidence="Alto",  # Stated Alto but only 1 entity! Rubric requires >= 2 entities for Alto.
    )
    merged_ctx = "[E1] Property prop-001\n[R1] LOCATED_IN"

    state = ExpertState(
        question="Detalhes?", graph_evidence=g_ev, merged_context=merged_ctx, answer=ans
    )
    res_state = answer_validator_node(state)

    assert res_state.answer is not None
    assert res_state.answer.confidence == "Médio"  # Downgraded!
    assert not res_state.errors


def test_validator_rejects_fabricated_citation():
    """Verify validator rejects citations not present in the merged context."""
    g_ev = GraphEvidence(
        cypher_executed="MATCH (n) ...",
        entities=[Entity(label="Property", key="prop-001", properties={})],
        relationships=[Relationship(type="LOCATED_IN", from_key="prop-001", to_key="b1")],
        row_count=1,
    )
    ans = GroundedAnswer(
        text="O imóvel fica no bairro.",
        entities_used=["[E99] Fabricated Entity"],  # [E99] does not exist!
        relationships_used=["[R1] LOCATED_IN"],
        confidence="Alto",
    )
    merged_ctx = "[E1] Property prop-001\n[R1] LOCATED_IN"

    state = ExpertState(
        question="Detalhes?", graph_evidence=g_ev, merged_context=merged_ctx, answer=ans
    )
    res_state = answer_validator_node(state)

    assert res_state.retry_count == 1
    assert "Citação fabricada" in res_state.errors[0]

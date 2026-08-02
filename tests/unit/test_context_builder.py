"""Unit tests for merge_context_node (app/agents/nodes/merge_context.py)."""

from __future__ import annotations

from app.agents.nodes.merge_context import merge_context_node
from app.agents.state import ExpertState
from app.models.evidence import DocChunk, DocEvidence, Entity, GraphEvidence, Relationship


def test_merge_context_empty_evidence():
    """Verify merge_context_node produces CONTEXTO VAZIO when no evidence is present."""
    state = ExpertState(question="Quanto custa um ap no Altiplano?")
    res_state = merge_context_node(state)
    assert res_state.merged_context is not None
    assert "CONTEXTO VAZIO" in res_state.merged_context


def test_merge_context_kg_first_and_formatting():
    """Verify merge_context_node places graph facts first with E# and R# tags."""
    g_ev = GraphEvidence(
        cypher_executed="MATCH (p:Property) ...",
        entities=[
            Entity(
                label="Property",
                key="prop-001",
                properties={"name": "Apto Altiplano", "price": 450000},
            ),
            Entity(label="Neighborhood", key="Altiplano", properties={"security_index": 8.5}),
        ],
        relationships=[
            Relationship(type="LOCATED_IN", from_key="prop-001", to_key="Altiplano", properties={})
        ],
        paths=[["Property(prop-001)", "LOCATED_IN", "Neighborhood(Altiplano)"]],
        row_count=1,
    )
    d_ev = DocEvidence(
        chunks=[DocChunk(text="Regras de financiamento MCMV.", source_file="regras.md", score=0.9)]
    )

    state = ExpertState(question="Detalhes do ap", graph_evidence=g_ev, doc_evidence=d_ev)
    res_state = merge_context_node(state)

    ctx = res_state.merged_context or ""
    assert "### FATOS DO GRAFO" in ctx
    assert "[E1] Property prop-001" in ctx
    assert "[E2] Neighborhood Altiplano" in ctx
    assert "[R1] (E1)-[LOCATED_IN]->(E2)" in ctx
    assert "### DOCUMENTOS" in ctx
    assert "[D1] regras.md" in ctx

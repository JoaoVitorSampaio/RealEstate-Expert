"""Unit tests for answer_parser (app/agents/answer_parser.py)."""

from __future__ import annotations

from app.agents.answer_parser import parse_answer
from app.models.evidence import GroundedAnswer


def test_parse_answer_success():
    """Verify parse_answer correctly extracts all sections and attributes."""
    raw = """
Resposta: O imóvel Apto 101 fica localizado no bairro Tambaú por R$ 250.000.

Entidades utilizadas:
- [E1] Property prop-001 (Apto 101)
- [E2] Neighborhood Tambaú

Relacionamentos utilizados:
- [R1] (Apto 101)-LOCATED_IN->(Tambaú)

Caminho no grafo:
- Property(prop-001) -> LOCATED_IN -> Neighborhood(tambu)

Nível de confiança: Alto — Fatos diretos do grafo respondem com precisão.
"""
    answer = parse_answer(raw)
    assert isinstance(answer, GroundedAnswer)
    assert "Apto 101" in answer.text
    assert len(answer.entities_used) == 2
    assert len(answer.relationships_used) == 1
    assert answer.confidence == "Alto"
    assert "Fatos diretos" in answer.confidence_reason


def test_parse_answer_missing_sections_returns_none():
    """Verify parse_answer returns None when required sections are missing."""
    raw = "Este texto não segue o formato obrigatório de resposta."
    assert parse_answer(raw) is None


def test_parse_answer_defaults_empty():
    """Verify parse_answer handles missing optional lists cleanly."""
    raw = """
Resposta: Não foram encontrados imóveis com essa especificação.

Nível de confiança: Baixo — Contexto vazio.
"""
    answer = parse_answer(raw)
    assert answer is not None
    assert answer.confidence == "Baixo"
    assert answer.entities_used == []
    assert answer.relationships_used == []

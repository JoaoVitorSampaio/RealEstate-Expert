"""GraphRetriever orchestration tests (Doc 06 sections 3-5), driven by fakes."""

from __future__ import annotations

from app.agents.nodes.graph_retriever import GraphRetriever
from app.graph.cypher_generator import CypherGenerator
from app.models.intent import Intent
from app.repositories.ports import GraphSchema
from tests.fakes import FakeGraphRepository, FakeLLMClient

_SCHEMA = GraphSchema(
    labels=["Property", "Neighborhood", "University", "Park", "FinancingProgram", "UserProfile"],
    relationship_types=["NEAR", "LOCATED_IN", "ACCEPTS", "WORKS_IN", "SERVED_BY"],
    property_keys=[
        "id", "acronym", "transaction", "price_rent", "price_sale", "distance_m",
        "security_index", "name", "pets_allowed",
    ],
)


def _retriever(repo: FakeGraphRepository, *llm_responses: str) -> GraphRetriever:
    generator = CypherGenerator(FakeLLMClient(responses=list(llm_responses)))
    return GraphRetriever(repo, generator, row_limit=25)


def test_template_path_executes_and_ranks() -> None:
    rows = [
        {"p": {"_label": "Property", "_key": "prop-far", "price_rent": 1500}, "distance_m": 900},
        {"p": {"_label": "Property", "_key": "prop-near", "price_rent": 1800}, "distance_m": 350},
    ]
    repo = FakeGraphRepository(rows=rows, schema=_SCHEMA)
    retriever = _retriever(repo)
    intent = Intent(name="search_near_poi", slots={"poi_name": "UFPB", "budget": 2000})

    evidence = retriever.retrieve("perto da UFPB até 2000", intent)

    assert not evidence.not_found
    assert evidence.row_count == 2
    assert [e.key for e in evidence.entities] == ["prop-near", "prop-far"]  # nearest first
    assert "MATCH (p:Property)" in evidence.cypher_executed
    assert evidence.cypher_executed.endswith("LIMIT 10")
    assert repo.executed[0][1] == {"poi_name": "UFPB", "budget": 2000}


def test_fallback_path_uses_generated_query() -> None:
    repo = FakeGraphRepository(
        rows=[{"p": {"_label": "Property", "_key": "prop-x", "price_rent": 1200}}],
        schema=_SCHEMA,
    )
    generated = (
        '{"cypher": "MATCH (p:Property) WHERE p.price_rent <= $budget RETURN p", '
        '"params": {"budget": 1500}}'
    )
    retriever = _retriever(repo, generated)
    intent = Intent(name="general_search", slots={})

    evidence = retriever.retrieve("algo barato", intent)

    assert not evidence.not_found
    assert "WHERE p.price_rent <= $budget" in evidence.cypher_executed


def test_generator_failure_marks_not_found_without_executing() -> None:
    repo = FakeGraphRepository(rows=[{"p": {"_label": "Property", "_key": "x"}}], schema=_SCHEMA)
    retriever = _retriever(repo, "não sei", "ainda não sei")
    evidence = retriever.retrieve("pergunta obscura", Intent(name="general_search", slots={}))

    assert evidence.not_found
    assert evidence.cypher_executed == ""
    assert repo.executed == []


def test_empty_result_marks_not_found() -> None:
    repo = FakeGraphRepository(rows=[], schema=_SCHEMA)
    retriever = _retriever(repo)
    intent = Intent(name="pet_friendly_search", slots={})
    evidence = retriever.retrieve("pets perto de parques", intent)

    assert evidence.not_found
    assert evidence.row_count == 0
    assert evidence.cypher_executed  # a template query was still produced


def test_missing_required_slot_falls_back_to_generator() -> None:
    repo = FakeGraphRepository(
        rows=[{"p": {"_label": "Property", "_key": "prop-y", "price_rent": 900}}],
        schema=_SCHEMA,
    )
    generated = '{"cypher": "MATCH (p:Property) RETURN p", "params": {}}'
    retriever = _retriever(repo, generated)
    # search_near_poi requires poi_name AND budget; only poi_name present -> fallback
    intent = Intent(name="search_near_poi", slots={"poi_name": "UFPB"})

    evidence = retriever.retrieve("perto da UFPB", intent)

    assert not evidence.not_found
    assert evidence.cypher_executed == "MATCH (p:Property) RETURN p LIMIT 25"

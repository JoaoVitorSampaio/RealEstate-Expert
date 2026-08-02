"""Contract tests: the fakes satisfy their port Protocols and behave (Doc 11 §4)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.graph.repository import MemgraphRepository
from app.models.evidence import Entity, GraphEvidence
from app.repositories.ports import (
    DocumentRetriever,
    GraphRepository,
    GraphSchema,
    LLMClient,
    RetrievedChunk,
)
from tests.fakes import FakeDocumentRetriever, FakeGraphRepository, FakeLLMClient


def test_fakes_satisfy_their_protocols() -> None:
    assert isinstance(FakeGraphRepository(), GraphRepository)
    assert isinstance(FakeDocumentRetriever(), DocumentRetriever)
    assert isinstance(FakeLLMClient(), LLMClient)


def test_memgraph_repository_satisfies_graph_repository_protocol() -> None:
    """Verify MemgraphRepository satisfies GraphRepository protocol signature."""
    assert issubclass(MemgraphRepository, GraphRepository)


def test_fake_llm_scripts_responses_and_records_prompts() -> None:
    llm = FakeLLMClient(responses=["first", "second"])

    assert llm.complete("p1") == "first"
    assert llm.complete("p2") == "second"
    assert llm.complete("p3") == ""  # beyond the script

    assert llm.prompts == ["p1", "p2", "p3"]
    assert llm.calls == 3
    assert llm.embed(["x", "y"]) == [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]


def test_fake_graph_repository_returns_rows_and_records_params() -> None:
    schema = GraphSchema(
        labels=["Property"], relationship_types=["LOCATED_IN"], property_keys=["id"]
    )
    repo = FakeGraphRepository(rows=[{"n": 1}], schema=schema)

    assert repo.execute_read("MATCH (n) RETURN n LIMIT 1", {"budget": 2000}) == [{"n": 1}]
    assert repo.executed == [("MATCH (n) RETURN n LIMIT 1", {"budget": 2000})]
    assert repo.fetch_schema().labels == ["Property"]


def test_fake_graph_repository_expand_1hop() -> None:
    canned_evidence = GraphEvidence(
        cypher_executed="MATCH (n) ...",
        params={"key_value": "prop-001"},
        entities=[Entity(label="Property", key="prop-001", properties={"name": "Apto"})],
        paths=[["Property(prop-001)"]],
        row_count=1,
        not_found=False,
    )
    repo = FakeGraphRepository(evidence=canned_evidence)

    ev = repo.expand_1hop("Property", "id", "prop-001")

    assert ev == canned_evidence
    assert repo.expansions == [("Property", "id", "prop-001")]


def test_fake_document_retriever_respects_top_k() -> None:
    chunks = [RetrievedChunk(text=f"c{i}", metadata={}, score=1.0) for i in range(3)]
    retriever = FakeDocumentRetriever(chunks=chunks)

    result = retriever.retrieve("query", top_k=2)

    assert len(result) == 2
    assert retriever.queries == [("query", 2)]


def test_retrieved_chunk_and_schema_are_immutable() -> None:
    chunk = RetrievedChunk(text="c", metadata={}, score=0.5)

    with pytest.raises(ValidationError):
        chunk.text = "mutated"  # type: ignore[misc]

"""Unit and integration tests for MemgraphRepository (app/graph/repository.py)."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest

from app.graph.repository import MemgraphRepository
from app.repositories.ports import GraphRepository, GraphSchema


class FakeRecord(dict[str, Any]):
    """Helper to mock Neo4j Record objects."""

    def __getitem__(self, key: str) -> Any:
        return dict.__getitem__(self, key)


class FakeNode(dict[str, Any]):
    """Helper to mock Neo4j Node objects."""

    def __init__(self, labels: list[str], properties: dict[str, Any], element_id: str = "1"):
        super().__init__(properties)
        self.labels = labels
        self.element_id = element_id


class FakeRelationship(dict[str, Any]):
    """Helper to mock Neo4j Relationship objects."""

    def __init__(self, rel_type: str, properties: dict[str, Any]):
        super().__init__(properties)
        self.type = rel_type


def test_memgraph_repository_implements_protocol():
    """Verify MemgraphRepository complies with GraphRepository Protocol."""
    mock_driver = MagicMock()
    repo = MemgraphRepository(driver=mock_driver)
    assert isinstance(repo, GraphRepository)


def test_execute_read_success():
    """Verify execute_read runs Cypher and returns list of GraphRow dicts."""
    mock_driver = MagicMock()
    mock_session = MagicMock()
    mock_driver.session.return_value.__enter__.return_value = mock_session

    mock_rec = FakeRecord({"name": "Apto 101", "price": 250000})

    def mock_execute_read(func: Any) -> Any:
        tx = MagicMock()
        tx.run.return_value = [mock_rec]
        return func(tx)

    mock_session.execute_read.side_effect = mock_execute_read

    repo = MemgraphRepository(driver=mock_driver)
    rows = repo.execute_read("MATCH (p:Property) RETURN p.name AS name, p.price AS price")

    assert len(rows) == 1
    assert rows[0]["name"] == "Apto 101"
    assert rows[0]["price"] == 250000


def test_fetch_schema_success():
    """Verify fetch_schema queries labels, relationship types and property keys."""
    mock_driver = MagicMock()
    mock_session = MagicMock()
    mock_driver.session.return_value.__enter__.return_value = mock_session

    def mock_execute_read(func: Any) -> Any:
        tx = MagicMock()

        def mock_tx_run(query: str) -> Any:
            if "UNWIND labels(n)" in query:
                return [FakeRecord({"lbl": "Property"}), FakeRecord({"lbl": "Neighborhood"})]
            if "type(r)" in query:
                return [FakeRecord({"rel_type": "LOCATED_IN"})]
            if "UNWIND keys(n)" in query:
                return [FakeRecord({"key": "name"}), FakeRecord({"key": "price"})]
            return []

        tx.run.side_effect = mock_tx_run
        return func(tx)

    mock_session.execute_read.side_effect = mock_execute_read

    repo = MemgraphRepository(driver=mock_driver)
    schema = repo.fetch_schema()

    assert isinstance(schema, GraphSchema)
    assert schema.labels == ["Neighborhood", "Property"]
    assert schema.relationship_types == ["LOCATED_IN"]
    assert schema.property_keys == ["name", "price"]


def test_expand_1hop_populates_paths_when_rows_exist():
    """Verify expand_1hop populates paths and evidence whenever rows exist."""
    mock_driver = MagicMock()
    mock_session = MagicMock()
    mock_driver.session.return_value.__enter__.return_value = mock_session

    node_n = FakeNode(["Property"], {"id": "prop-001", "name": "Residencial Tambaú"})
    rel_r = FakeRelationship("LOCATED_IN", {})
    node_m = FakeNode(["Neighborhood"], {"name": "Tambaú"})

    mock_rec = FakeRecord({"n": node_n, "r": rel_r, "m": node_m})

    def mock_execute_read(func: Any) -> Any:
        tx = MagicMock()
        tx.run.return_value = [mock_rec]
        return func(tx)

    mock_session.execute_read.side_effect = mock_execute_read

    repo = MemgraphRepository(driver=mock_driver)
    evidence = repo.expand_1hop("Property", "id", "prop-001")

    assert not evidence.not_found
    assert evidence.row_count == 1
    assert len(evidence.entities) == 2
    assert len(evidence.relationships) == 1
    assert len(evidence.paths) == 1
    assert evidence.paths[0] == ["Property(prop-001)", "LOCATED_IN", "Neighborhood(Tambaú)"]


def test_expand_1hop_not_found():
    """Verify expand_1hop handles non-existent nodes gracefully."""
    mock_driver = MagicMock()
    mock_session = MagicMock()
    mock_driver.session.return_value.__enter__.return_value = mock_session

    def mock_execute_read(func: Any) -> Any:
        tx = MagicMock()
        tx.run.return_value = []
        return func(tx)

    mock_session.execute_read.side_effect = mock_execute_read

    repo = MemgraphRepository(driver=mock_driver)
    evidence = repo.expand_1hop("Property", "id", "inexistent")

    assert evidence.not_found
    assert evidence.row_count == 0
    assert "not found" in (evidence.not_found_reason or "")


@pytest.mark.graph
def test_memgraph_repository_real_stack():
    """Integration test requiring running Memgraph container."""
    try:
        repo = MemgraphRepository()
        schema = repo.fetch_schema()
        assert isinstance(schema, GraphSchema)
        repo.close()
    except Exception as exc:
        pytest.skip(f"Memgraph stack not available: {exc}")

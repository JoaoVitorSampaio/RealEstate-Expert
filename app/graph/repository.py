"""Memgraph repository implementation for Knowledge Graph access (Doc 02 §1.1, Doc 06 §4).

``MemgraphRepository`` is the concrete implementation of the ``GraphRepository`` port.
Per Phase 06 rules, vendor SDK imports (``neo4j``) are restricted to this file.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

from neo4j import Auth, GraphDatabase, RoutingControl

from app.models.evidence import Entity, GraphEvidence, Relationship
from app.repositories.ports import GraphRepository, GraphRow, GraphSchema
from app.utils.config import get_settings


class MemgraphRepository(GraphRepository):
    """Concrete Memgraph adapter providing read-only access and 1-hop graph expansions."""

    def __init__(
        self,
        driver: Any | None = None,
        uri: str | None = None,
        auth: tuple[str, str] | Auth | None = None,
    ) -> None:
        """Initialize repository using an existing driver or connection credentials."""
        if driver is not None:
            self._driver = driver
        else:
            settings = get_settings()
            target_uri = uri or settings.memgraph_uri
            user = settings.memgraph_user
            password = (
                settings.memgraph_password.get_secret_value()
                if settings.memgraph_password
                else None
            )

            if auth is None and user and password:
                target_auth: Any = (user, password)
            else:
                target_auth = auth

            self._driver = GraphDatabase.driver(target_uri, auth=target_auth)

    def close(self) -> None:
        """Close the underlying Neo4j/Memgraph driver."""
        if hasattr(self._driver, "close"):
            self._driver.close()

    def execute_read(self, cypher: str, params: Mapping[str, Any] | None = None) -> list[GraphRow]:
        """Execute a read-only Cypher query and return rows as dictionaries."""
        parameters = dict(params or {})

        def _tx_read(tx: Any) -> list[GraphRow]:
            result = tx.run(cypher, parameters)
            rows: list[GraphRow] = []
            for record in result:
                row_dict: GraphRow = {}
                for key, value in record.items():
                    row_dict[key] = self._serialize_value(value)
                rows.append(row_dict)
            return rows

        with self._driver.session(default_access_mode=RoutingControl.READ) as session:
            res = session.execute_read(_tx_read)
            return cast(list[GraphRow], res)

    def fetch_schema(self) -> GraphSchema:
        """Introspect labels, relationship types, and property keys from the graph."""

        def _tx_schema(tx: Any) -> GraphSchema:
            # Labels
            labels_res = tx.run("MATCH (n) UNWIND labels(n) AS lbl RETURN DISTINCT lbl")
            labels = sorted({rec["lbl"] for rec in labels_res if rec["lbl"]})

            # Relationship Types
            rels_res = tx.run("MATCH ()-[r]->() RETURN DISTINCT type(r) AS rel_type")
            rel_types = sorted({rec["rel_type"] for rec in rels_res if rec["rel_type"]})

            # Property Keys (Nodes & Relationships)
            props_nodes = tx.run("MATCH (n) UNWIND keys(n) AS key RETURN DISTINCT key")
            props_rels = tx.run("MATCH ()-[r]->() UNWIND keys(r) AS key RETURN DISTINCT key")
            prop_keys = sorted(
                {rec["key"] for rec in props_nodes if rec["key"]}
                | {rec["key"] for rec in props_rels if rec["key"]}
            )

            return GraphSchema(
                labels=labels,
                relationship_types=rel_types,
                property_keys=prop_keys,
            )

        with self._driver.session(default_access_mode=RoutingControl.READ) as session:
            res = session.execute_read(_tx_schema)
            return cast(GraphSchema, res)

    def expand_1hop(self, label: str, key_property: str, key_value: Any) -> GraphEvidence:
        """Perform a 1-hop expansion around a target node and return GraphEvidence."""
        query = (
            f"MATCH (n:`{label}` {{{key_property}: $key_value}})\n"
            "OPTIONAL MATCH (n)-[r]-(m)\n"
            "RETURN n, r, m"
        )
        params = {"key_value": key_value}

        def _tx_expand(tx: Any) -> GraphEvidence:
            result = tx.run(query, params)
            records = list(result)
            if not records or records[0]["n"] is None:
                return GraphEvidence(
                    cypher_executed=query,
                    params=params,
                    row_count=0,
                    not_found=True,
                    not_found_reason=f"Node :{label} {{{key_property}: '{key_value}'}} not found",
                )

            entities_map: dict[str, Entity] = {}
            relationships_list: list[Relationship] = []
            paths_set: set[tuple[str, ...]] = set()

            for rec in records:
                node_n = rec.get("n")
                rel_r = rec.get("r")
                node_m = rec.get("m")

                if node_n is not None:
                    e_n = self._node_to_entity(node_n)
                    if e_n:
                        entities_map[e_n.key] = e_n

                if node_m is not None:
                    e_m = self._node_to_entity(node_m)
                    if e_m:
                        entities_map[e_m.key] = e_m

                if node_n is not None and rel_r is not None and node_m is not None:
                    rel_obj = self._rel_to_relationship(rel_r, node_n, node_m)
                    if rel_obj:
                        relationships_list.append(rel_obj)

                    n_lbl = self._primary_label(node_n)
                    n_id = self._node_identifier(node_n)
                    m_lbl = self._primary_label(node_m)
                    m_id = self._node_identifier(node_m)
                    r_type = getattr(rel_r, "type", "RELATED_TO")

                    path_tuple = (f"{n_lbl}({n_id})", r_type, f"{m_lbl}({m_id})")
                    paths_set.add(path_tuple)

            paths = [list(p) for p in sorted(paths_set)]
            entities = list(entities_map.values())

            # If node exists without 1-hop neighbors, create path representation for self
            if not paths and entities:
                primary = entities[0]
                paths = [[f"{primary.label}({primary.key})"]]

            return GraphEvidence(
                cypher_executed=query,
                params=params,
                entities=entities,
                relationships=relationships_list,
                paths=paths,
                row_count=len(records),
                not_found=False,
            )

        with self._driver.session(default_access_mode=RoutingControl.READ) as session:
            res = session.execute_read(_tx_expand)
            return cast(GraphEvidence, res)

    def _serialize_value(self, val: Any) -> Any:
        """Convert Neo4j Node/Relationship objects to plain dicts or primitive values."""
        if hasattr(val, "items") and callable(val.items):
            return dict(val)
        if isinstance(val, (list, tuple)):
            return [self._serialize_value(item) for item in val]
        return val

    def _primary_label(self, node: Any) -> str:
        labels = list(getattr(node, "labels", []))
        return labels[0] if labels else "Node"

    def _node_identifier(self, node: Any) -> str:
        props = dict(node)
        for key in ("id", "code", "name", "title"):
            if key in props:
                return str(props[key])
        return str(getattr(node, "element_id", getattr(node, "id", "unknown")))

    def _node_to_entity(self, node: Any) -> Entity | None:
        if node is None:
            return None
        label = self._primary_label(node)
        key = self._node_identifier(node)
        props = dict(node)
        return Entity(label=label, key=key, properties=props)

    def _rel_to_relationship(self, rel: Any, start_node: Any, end_node: Any) -> Relationship | None:
        if rel is None:
            return None
        r_type = getattr(rel, "type", "RELATED_TO")
        from_key = self._node_identifier(start_node)
        to_key = self._node_identifier(end_node)
        props = dict(rel)
        return Relationship(type=r_type, from_key=from_key, to_key=to_key, properties=props)

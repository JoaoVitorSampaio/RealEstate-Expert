"""GraphRAG retrieval node (Doc 06 sections 3-5).

Orchestrates the graph side of the pipeline: acquire a query (template-first,
LLM fallback), validate it, execute it against the ``GraphRepository`` port,
turn rows into ranked entities, and return ``GraphEvidence``. Rich relationship
and path serialization is the ``MemgraphRepository``'s job (Doc 06 §4); this node
consumes the row projection the port exposes.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from app.graph.cypher_generator import CypherGenerator
from app.graph.ranker import DEFAULT_TOP_N, rank
from app.graph.templates import template_for
from app.graph.validator import validate
from app.models.evidence import Entity, GraphEvidence
from app.models.intent import Intent
from app.repositories.ports import GraphRepository, GraphRow


class GraphRetriever:
    """Acquire → validate → execute → rank → ``GraphEvidence`` (Doc 06)."""

    def __init__(
        self,
        repository: GraphRepository,
        generator: CypherGenerator,
        *,
        row_limit: int,
        top_n: int = DEFAULT_TOP_N,
    ) -> None:
        self._repository = repository
        self._generator = generator
        self._row_limit = row_limit
        self._top_n = top_n

    def retrieve(self, question: str, intent: Intent) -> GraphEvidence:
        schema = self._repository.fetch_schema()
        acquired = self._acquire(question, intent, schema)
        if acquired is None:
            return GraphEvidence(
                cypher_executed="",
                not_found=True,
                not_found_reason="nenhuma consulta pôde ser gerada para a pergunta",
            )

        cypher, params = acquired
        params = dict(params)
        if "$row_limit" in cypher and "row_limit" not in params:
            params["row_limit"] = self._row_limit

        rows = self._repository.execute_read(cypher, params)
        ranked = rank(intent.name, _rows_to_entities(rows), top_n=self._top_n)
        return GraphEvidence(
            cypher_executed=cypher,
            params=dict(params),
            entities=ranked,
            row_count=len(rows),
            not_found=not rows,
            not_found_reason=None if rows else "a consulta não retornou resultados",
        )

    def _acquire(
        self, question: str, intent: Intent, schema: Any
    ) -> tuple[str, dict[str, Any]] | None:
        template = template_for(intent.name)
        if template is not None and template.matches(intent.slots):
            cypher = validate(
                template.cypher, schema, row_limit=self._row_limit, source="template"
            )
            return cypher, template.build_params(intent.slots)

        generated = self._generator.generate(question, intent, schema, row_limit=self._row_limit)
        if generated is None:
            return None
        return generated.cypher, generated.params


def _rows_to_entities(rows: list[GraphRow]) -> list[Entity]:
    """Project result rows into deduplicated entities.

    Convention: a row value that is a mapping is a node projection (``_label`` /
    ``_key`` plus properties); scalar columns of the same row (e.g. an aliased
    ``distance_m``) are merged onto every node of that row so the ranker can read
    them.
    """
    entities: list[Entity] = []
    seen: set[tuple[str, str]] = set()
    for row in rows:
        scalars = {k: v for k, v in row.items() if not isinstance(v, Mapping)}
        for alias, value in row.items():
            if not isinstance(value, Mapping):
                continue
            label = str(value.get("_label", alias))
            key = _node_key(value)
            properties = {k: v for k, v in value.items() if not str(k).startswith("_")}
            properties.update(scalars)
            dedup = (label, key)
            if dedup in seen:
                continue
            seen.add(dedup)
            entities.append(Entity(label=label, key=key, properties=properties))
    return entities


def _node_key(node: Mapping[str, Any]) -> str:
    for candidate in ("_key", "id", "name", "acronym", "line_number"):
        value = node.get(candidate)
        if value is not None:
            return str(value)
    return ""

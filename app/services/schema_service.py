"""Schema introspection service with caching (Doc 02 §5, Doc 03 §9).

``SchemaService`` caches the introspected ``GraphSchema`` from a ``GraphRepository``.
It feeds the Cypher validator whitelist (Doc 11 §2.1) and the ``GET /graph/schema`` endpoint.
"""

from __future__ import annotations

from app.repositories.ports import GraphRepository, GraphSchema


class SchemaService:
    """Introspects and caches the Knowledge Graph schema."""

    def __init__(self, repository: GraphRepository) -> None:
        """Initialize service with a concrete or fake GraphRepository."""
        self._repository = repository
        self._cached_schema: GraphSchema | None = None

    def get_schema(self, force_reload: bool = False) -> GraphSchema:
        """Return cached GraphSchema, reloading from repository if stale, empty, or forced."""
        if self._cached_schema is None or force_reload or not self._cached_schema.labels:
            self._cached_schema = self._repository.fetch_schema()
        return self._cached_schema

    def clear_cache(self) -> None:
        """Clear the cached schema."""
        self._cached_schema = None

"""Health-check response schema (Doc 09 §1 — ``GET /health``).

The health endpoint always returns 200; the body carries degradation signals
so monitoring dashboards and Docker healthchecks can react accordingly.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    """Response payload for ``GET /health``."""

    model_config = ConfigDict(frozen=True)

    status: str  # "ok" | "degraded"
    memgraph: bool

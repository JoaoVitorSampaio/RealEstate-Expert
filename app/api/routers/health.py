"""Health check router (Doc 09 §1, §3).

Exposes ``GET /health`` to probe Memgraph connectivity and report system status.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_graph_repository
from app.repositories.ports import GraphRepository
from app.schemas.health import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check(
    repo: Annotated[GraphRepository, Depends(get_graph_repository)],
) -> HealthResponse:
    """Return health status of the service and its dependencies."""
    memgraph_ok = False
    try:
        rows = repo.execute_read("RETURN 1 AS alive")
        if rows and rows[0].get("alive") == 1:
            memgraph_ok = True
    except Exception:
        memgraph_ok = False

    status = "ok" if memgraph_ok else "degraded"
    return HealthResponse(status=status, memgraph=memgraph_ok)

"""Graph schema introspection router (Doc 09 §1, §3).

Exposes ``GET /graph/schema`` to return cached schema details.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_schema_service
from app.repositories.ports import GraphSchema
from app.services.schema_service import SchemaService

router = APIRouter(prefix="/graph", tags=["Graph"])


@router.get("/schema", response_model=GraphSchema)
async def get_schema(
    schema_service: Annotated[SchemaService, Depends(get_schema_service)],
) -> GraphSchema:
    """Return Knowledge Graph labels, relationship types, and property keys."""
    return schema_service.get_schema()

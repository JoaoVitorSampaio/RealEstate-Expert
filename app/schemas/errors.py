"""RFC 7807 problem-details error envelope (Doc 09 §3).

Every error response from the API uses this schema so clients can rely on a
consistent ``{code, detail}`` structure.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ErrorResponse(BaseModel):
    """Standard error envelope returned by all non-2xx responses."""

    model_config = ConfigDict(frozen=True)

    code: str
    detail: str

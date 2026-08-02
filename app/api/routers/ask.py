"""Query router for Expert Agent (Doc 09 §1, §3).

Exposes ``POST /ask`` to answer user questions grounded in GraphRAG + RAG.
"""

from __future__ import annotations

import asyncio
from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_ask_service
from app.api.errors import ProfileNotFoundError
from app.api.middleware import RateLimiter
from app.schemas.ask import AskRequest, AskResponse, TraceSchema
from app.services.ask_service import AskService
from app.utils.config import Settings, get_settings

router = APIRouter(tags=["Ask"])

# Module-level rate limiter initialized lazily per settings
_rate_limiter: RateLimiter | None = None


def get_rate_limiter(settings: Settings) -> RateLimiter:
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter(requests_per_second=settings.ask_rate_limit)
    return _rate_limiter


KNOWN_PROFILES = {"user-ana", "user-bruno", "user-carla", "ana", "bruno", "carla"}


@router.post("/ask", response_model=AskResponse)
async def ask_question(
    request: AskRequest,
    ask_service: Annotated[AskService, Depends(get_ask_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AskResponse:
    """Process a user question and return a grounded answer."""
    # 1. Rate limiting check
    limiter = get_rate_limiter(settings)
    limiter.check()

    # 2. Profile validation if provided
    if request.profile_id is not None:
        normalized_pid = request.profile_id.lower().strip()
        if normalized_pid not in KNOWN_PROFILES and not normalized_pid.startswith("user-"):
            raise ProfileNotFoundError(request.profile_id)

    # 3. Execute ask_service in worker thread to prevent event loop blocking
    print(f"\n[API] PERGUNTA RECEBIDA: {request.question!r}")
    if request.profile_id:
        print(f"[API] Perfil selecionado: {request.profile_id}")
    print("[API] Orquestrando ExpertFlow via LangGraph (GraphRAG + Vector RAG)...")

    answer = await asyncio.to_thread(ask_service.ask, request.question)

    print(f"[API] Resposta gerada! Confianca: {answer.confidence.upper()}")
    if answer.trace:
        print(f"[API] Intencao: {answer.trace.intent_classified} | Entidades do Grafo: {answer.trace.entities_count} | Chunks de Doc: {answer.trace.doc_chunks_count}")
        if answer.trace.cypher_executed:
            print(f"[API] Cypher executada: {answer.trace.cypher_executed}")

    # 4. Map GroundedAnswer to AskResponse schema
    trace_schema: TraceSchema | None = None
    if answer.trace is not None:
        trace_schema = TraceSchema(
            intent_classified=answer.trace.intent_classified,
            slots=answer.trace.slots,
            cypher_executed=answer.trace.cypher_executed,
            cypher_params=answer.trace.cypher_params,
            entities_count=answer.trace.entities_count,
            doc_chunks_count=answer.trace.doc_chunks_count,
            confidence=answer.trace.confidence,
            validation_verdict=answer.trace.validation_verdict,
        )

    return AskResponse(
        answer=answer.text,
        entities_used=answer.entities_used,
        relationships_used=answer.relationships_used,
        graph_paths=answer.graph_paths,
        confidence=answer.confidence,
        confidence_reason=answer.confidence_reason,
        sources=answer.sources,
        trace=trace_schema,
    )

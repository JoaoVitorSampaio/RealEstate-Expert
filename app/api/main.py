"""FastAPI Application Factory and Main Entry Point (Doc 09 §1).

Defines ``create_app()``, exception handlers, middlewares, and router inclusion.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.api.errors import (
    GraphUnavailableError,
    IngestionAlreadyRunningError,
    ProfileNotFoundError,
    RateLimitExceededError,
)
from app.api.middleware import CorrelationIdMiddleware, RequestLoggingMiddleware
from app.api.routers import ask, health, ingest, schema
from app.llm.errors import LLMProviderError
from app.rag.errors import IndexNotFoundError, ManifestMismatchError
from app.schemas.errors import ErrorResponse
from app.utils.config import get_settings
from app.utils.logging import configure_logging, get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> Any:
    """Lifespan context manager to handle application startup and shutdown."""
    settings = get_settings()
    configure_logging(settings.log_level)
    logger.info("api_startup", version="1.0.0", env=settings.env)
    yield
    logger.info("api_shutdown")


def create_app() -> FastAPI:
    """Application factory for RealEstate Expert API (Doc 09 §1)."""
    settings = get_settings()

    app = FastAPI(
        title="RealEstate Expert API",
        version="1.0.0",
        description="Sistema Especialista Imobiliário com GraphRAG + Document RAG",
        lifespan=lifespan,
    )

    # Middlewares (order matters: outer -> inner)
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(CorrelationIdMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.cors_origin, "http://localhost:8501", "*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Router registration
    app.include_router(health.router)
    app.include_router(schema.router)
    app.include_router(ask.router)
    app.include_router(ingest.router)

    # -----------------------------------------------------------------------
    # Exception Handlers (Problem Details mapping - Doc 09 §3)
    # -----------------------------------------------------------------------

    @app.exception_handler(RequestValidationError)
    @app.exception_handler(ValidationError)
    async def validation_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        error_resp = ErrorResponse(code="validation_error", detail=str(exc))
        return JSONResponse(status_code=422, content=error_resp.model_dump())

    @app.exception_handler(ProfileNotFoundError)
    async def profile_not_found_handler(
        request: Request, exc: ProfileNotFoundError
    ) -> JSONResponse:
        error_resp = ErrorResponse(code=exc.code, detail=exc.message)
        return JSONResponse(status_code=404, content=error_resp.model_dump())

    @app.exception_handler(IndexNotFoundError)
    async def index_not_found_handler(
        request: Request, exc: IndexNotFoundError
    ) -> JSONResponse:
        error_resp = ErrorResponse(code="index_not_found", detail=str(exc))
        return JSONResponse(status_code=404, content=error_resp.model_dump())

    @app.exception_handler(ManifestMismatchError)
    async def manifest_mismatch_handler(
        request: Request, exc: ManifestMismatchError
    ) -> JSONResponse:
        error_resp = ErrorResponse(code="manifest_mismatch", detail=str(exc))
        return JSONResponse(status_code=409, content=error_resp.model_dump())

    @app.exception_handler(IngestionAlreadyRunningError)
    async def ingestion_running_handler(
        request: Request, exc: IngestionAlreadyRunningError
    ) -> JSONResponse:
        error_resp = ErrorResponse(code=exc.code, detail=exc.message)
        return JSONResponse(status_code=409, content=error_resp.model_dump())

    @app.exception_handler(RateLimitExceededError)
    async def rate_limit_handler(request: Request, exc: RateLimitExceededError) -> JSONResponse:
        error_resp = ErrorResponse(code=exc.code, detail=exc.message)
        return JSONResponse(status_code=429, content=error_resp.model_dump())

    @app.exception_handler(LLMProviderError)
    async def llm_provider_error_handler(
        request: Request, exc: LLMProviderError
    ) -> JSONResponse:
        error_resp = ErrorResponse(code="llm_provider_error", detail=str(exc))
        return JSONResponse(status_code=502, content=error_resp.model_dump())

    @app.exception_handler(GraphUnavailableError)
    @app.exception_handler(ConnectionError)
    @app.exception_handler(OSError)
    async def graph_unavailable_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        error_resp = ErrorResponse(code="graph_unavailable", detail="Memgraph indisponível. Verifique se o banco de dados está em execução.")
        return JSONResponse(status_code=503, content=error_resp.model_dump())

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        code_map = {
            400: "bad_request",
            403: "forbidden",
            404: "not_found",
            409: "conflict",
            422: "validation_error",
            429: "rate_limit_exceeded",
            500: "internal_error",
        }
        code = code_map.get(exc.status_code, "http_error")
        error_resp = ErrorResponse(code=code, detail=str(exc.detail))
        return JSONResponse(status_code=exc.status_code, content=error_resp.model_dump())

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.error("unhandled_exception", error=str(exc), exc_info=True)
        error_resp = ErrorResponse(
            code="internal_error", detail="Ocorreu um erro interno no servidor."
        )
        return JSONResponse(status_code=500, content=error_resp.model_dump())

    return app


app = create_app()

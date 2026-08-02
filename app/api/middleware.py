"""FastAPI middleware for correlation ID, request logging, and rate limiting (Doc 09 §4, §5)."""

from __future__ import annotations

import time
import uuid
from collections import deque
from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.api.errors import RateLimitExceededError
from app.utils.logging import bind_correlation_id, clear_correlation_id, get_logger

logger = get_logger(__name__)


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Middleware that injects X-Correlation-Id header and binds to structlog context."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        corr_id = request.headers.get("X-Correlation-Id") or str(uuid.uuid4())
        bind_correlation_id(corr_id)
        try:
            response = await call_next(request)
            response.headers["X-Correlation-Id"] = corr_id
            return response
        finally:
            clear_correlation_id()


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs HTTP method, path, status code, and latency."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        start_time = time.perf_counter()
        response = await call_next(request)
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

        logger.info(
            "http_request",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            latency_ms=latency_ms,
        )
        return response


class RateLimiter:
    """Simple in-memory sliding window rate limiter for POST /ask (Doc 09 §4)."""

    def __init__(self, requests_per_second: int = 5, window_seconds: float = 1.0) -> None:
        self.max_requests = requests_per_second
        self.window_seconds = window_seconds
        self.timestamps: deque[float] = deque()

    def check(self) -> None:
        """Check if request rate is within limit. Raises RateLimitExceededError if exceeded."""
        now = time.monotonic()
        while self.timestamps and self.timestamps[0] <= now - self.window_seconds:
            self.timestamps.popleft()

        if len(self.timestamps) >= self.max_requests:
            raise RateLimitExceededError()

        self.timestamps.append(now)

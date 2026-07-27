"""Structured logging (structlog) emitting JSON to stdout.

A per-request correlation id is carried in a :class:`contextvars.ContextVar`
so every log line produced while handling one question shares the same id
(Doc 02 §6). Binding is optional: when no id is bound, the field is omitted.
"""

from __future__ import annotations

import contextvars
import logging
import sys
from typing import cast

import structlog
from structlog.typing import EventDict, FilteringBoundLogger, WrappedLogger

_correlation_id: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "correlation_id", default=None
)


def bind_correlation_id(correlation_id: str) -> None:
    """Bind a correlation id for the current context."""
    _correlation_id.set(correlation_id)


def get_correlation_id() -> str | None:
    """Return the correlation id bound to the current context, if any."""
    return _correlation_id.get()


def clear_correlation_id() -> None:
    """Remove any correlation id bound to the current context."""
    _correlation_id.set(None)


def _add_correlation_id(
    _logger: WrappedLogger, _method_name: str, event_dict: EventDict
) -> EventDict:
    """structlog processor: inject the bound correlation id when present."""
    correlation_id = _correlation_id.get()
    if correlation_id is not None:
        event_dict["correlation_id"] = correlation_id
    return event_dict


def configure_logging(level: str = "INFO") -> None:
    """Configure structlog for JSON logging at ``level`` (idempotent)."""
    level_number = logging.getLevelNamesMapping().get(level.upper(), logging.INFO)
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=level_number)
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            _add_correlation_id,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level_number),
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None) -> FilteringBoundLogger:
    """Return a bound structlog logger."""
    return cast(FilteringBoundLogger, structlog.get_logger(name))

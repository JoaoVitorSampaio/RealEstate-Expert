"""Retry/backoff helper shared by the adapters (Doc 06 §4 phase rule).

No new dependency is introduced (``tenacity`` is not in Doc 00 §5): this is a
small, explicit retry loop. Per-call *timeouts* are configured on the vendor
SDK client itself (constructor ``timeout``); this module handles *retries*.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import TypeVar

from app.llm.errors import LLMProviderError

T = TypeVar("T")


def call_with_retries(
    operation: Callable[[], T],
    *,
    provider: str,
    retries: int,
    backoff: float,
) -> T:
    """Run ``operation``, retrying transient failures up to ``retries`` times.

    ``retries`` is the number of *extra* attempts after the first (so ``2``
    means up to three calls). Between attempts we sleep ``backoff * 2**n``
    seconds (exponential). ``LLMProviderError`` raised by the operation is
    considered terminal and re-raised immediately; any other exception is
    treated as transient and wrapped into ``LLMProviderError`` once exhausted.
    """
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            return operation()
        except LLMProviderError:
            raise
        except Exception as exc:  # normalized into LLMProviderError once exhausted
            last_exc = exc
            if attempt < retries and backoff > 0:
                time.sleep(backoff * (2**attempt))
    raise LLMProviderError(
        f"{provider}: chamada falhou após {retries + 1} tentativa(s)",
        provider=provider,
    ) from last_exc

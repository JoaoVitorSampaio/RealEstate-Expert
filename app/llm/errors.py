"""Typed errors for the LLM adapters (Doc 06 §4 — ``LLMProviderError``)."""

from __future__ import annotations


class LLMProviderError(RuntimeError):
    """A provider call failed, or a provider was misconfigured.

    Adapters never leak raw vendor SDK exceptions to the application layer:
    transport failures, missing credentials and unsupported operations are all
    surfaced as this single typed error, carrying the offending ``provider``.
    """

    def __init__(self, message: str, *, provider: str | None = None) -> None:
        super().__init__(message)
        self.provider = provider

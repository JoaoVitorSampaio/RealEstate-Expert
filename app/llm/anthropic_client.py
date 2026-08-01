"""Anthropic (Claude) adapter for the ``LLMClient`` port (Doc 00 §5, Doc 06 §4).

Model names are **never** hardcoded (CLAUDE.md): the caller injects
``model`` from ``Settings.llm_model``. Anthropic exposes no embeddings endpoint,
so ``embed`` raises ``LLMProviderError`` — embeddings are configured on a
different provider via ``EMBEDDING_PROVIDER``.
"""

from __future__ import annotations

from typing import Any

from app.llm._resilience import call_with_retries
from app.llm.errors import LLMProviderError

_PROVIDER = "anthropic"


class AnthropicClient:
    """``LLMClient`` backed by the Anthropic Messages API (text only)."""

    def __init__(
        self,
        *,
        model: str,
        api_key: str,
        default_max_tokens: int = 4096,
        timeout: float = 30.0,
        retries: int = 2,
        backoff: float = 0.5,
        client: Any = None,
    ) -> None:
        self._model = model
        self._default_max_tokens = default_max_tokens
        self._retries = retries
        self._backoff = backoff
        self._client: Any = client if client is not None else self._build_client(api_key, timeout)

    @staticmethod
    def _build_client(api_key: str, timeout: float) -> Any:
        try:
            from anthropic import Anthropic
        except ImportError as exc:  # pragma: no cover - environment-dependent
            raise LLMProviderError("SDK 'anthropic' não instalado", provider=_PROVIDER) from exc
        return Anthropic(api_key=api_key, timeout=timeout)

    def complete(
        self, prompt: str, *, temperature: float = 0.0, max_tokens: int | None = None
    ) -> str:
        def _op() -> str:
            response = self._client.messages.create(
                model=self._model,
                max_tokens=max_tokens or self._default_max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}],
            )
            parts = [block.text for block in response.content if block.type == "text"]
            return "".join(parts)

        return call_with_retries(
            _op, provider=_PROVIDER, retries=self._retries, backoff=self._backoff
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        raise LLMProviderError(
            "Anthropic não oferece embeddings; configure EMBEDDING_PROVIDER "
            "para openai, gemini ou ollama",
            provider=_PROVIDER,
        )

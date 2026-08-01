"""Ollama adapter for the ``LLMClient`` port (Doc 00 §5 — zero-cost local path).

Ollama is the free, local provider (Doc 00 §5): it takes a ``base_url`` instead
of an API key. The injected ``client`` mirrors the ``ollama.Client`` surface
used here (``chat`` and ``embed``).
"""

from __future__ import annotations

from typing import Any

from app.llm._resilience import call_with_retries
from app.llm.errors import LLMProviderError

_PROVIDER = "ollama"


class OllamaClient:
    """``LLMClient`` backed by a local/remote Ollama server."""

    def __init__(
        self,
        *,
        model: str,
        embedding_model: str,
        base_url: str | None = None,
        retries: int = 2,
        backoff: float = 0.5,
        client: Any = None,
    ) -> None:
        self._model = model
        self._embedding_model = embedding_model
        self._retries = retries
        self._backoff = backoff
        self._client: Any = client if client is not None else self._build_client(base_url)

    @staticmethod
    def _build_client(base_url: str | None) -> Any:
        try:
            from ollama import Client
        except ImportError as exc:  # pragma: no cover - environment-dependent
            raise LLMProviderError("SDK 'ollama' não instalado", provider=_PROVIDER) from exc
        return Client(host=base_url)

    def complete(
        self, prompt: str, *, temperature: float = 0.0, max_tokens: int | None = None
    ) -> str:
        def _op() -> str:
            options: dict[str, Any] = {"temperature": temperature}
            if max_tokens is not None:
                options["num_predict"] = max_tokens
            response = self._client.chat(
                model=self._model,
                messages=[{"role": "user", "content": prompt}],
                options=options,
            )
            content = response["message"]["content"]
            return "" if content is None else str(content)

        return call_with_retries(
            _op, provider=_PROVIDER, retries=self._retries, backoff=self._backoff
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        def _op() -> list[list[float]]:
            response = self._client.embed(model=self._embedding_model, input=texts)
            return [[float(value) for value in vector] for vector in response["embeddings"]]

        return call_with_retries(
            _op, provider=_PROVIDER, retries=self._retries, backoff=self._backoff
        )

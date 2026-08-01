"""OpenAI adapter for the ``LLMClient`` port (Doc 00 §5, Doc 06 §4).

The ``openai`` SDK is imported lazily inside ``_build_client`` so this module
stays importable without the package installed, and so tests can inject a
scripted client via the ``client`` argument (dependency injection seam).
"""

from __future__ import annotations

from typing import Any

from app.llm._resilience import call_with_retries
from app.llm.errors import LLMProviderError

_PROVIDER = "openai"


class OpenAIClient:
    """``LLMClient`` backed by the OpenAI Chat Completions + Embeddings APIs."""

    def __init__(
        self,
        *,
        model: str,
        embedding_model: str,
        api_key: str,
        timeout: float = 30.0,
        retries: int = 2,
        backoff: float = 0.5,
        client: Any = None,
    ) -> None:
        self._model = model
        self._embedding_model = embedding_model
        self._retries = retries
        self._backoff = backoff
        self._client: Any = client if client is not None else self._build_client(api_key, timeout)

    @staticmethod
    def _build_client(api_key: str, timeout: float) -> Any:
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - environment-dependent
            raise LLMProviderError("SDK 'openai' não instalado", provider=_PROVIDER) from exc
        return OpenAI(api_key=api_key, timeout=timeout)

    def complete(
        self, prompt: str, *, temperature: float = 0.0, max_tokens: int | None = None
    ) -> str:
        def _op() -> str:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = response.choices[0].message.content
            return "" if content is None else str(content)

        return call_with_retries(
            _op, provider=_PROVIDER, retries=self._retries, backoff=self._backoff
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        def _op() -> list[list[float]]:
            response = self._client.embeddings.create(model=self._embedding_model, input=texts)
            return [[float(value) for value in item.embedding] for item in response.data]

        return call_with_retries(
            _op, provider=_PROVIDER, retries=self._retries, backoff=self._backoff
        )

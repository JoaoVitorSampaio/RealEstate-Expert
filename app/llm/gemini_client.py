"""Google Gemini adapter for the ``LLMClient`` port (Doc 00 §5, Doc 06 §4).

The injected ``client`` mirrors the ``google.generativeai`` module surface this
adapter uses (``GenerativeModel`` and ``embed_content``), so tests can supply a
scripted stand-in without the SDK installed.
"""

from __future__ import annotations

from typing import Any

from app.llm._resilience import call_with_retries
from app.llm.errors import LLMProviderError

_PROVIDER = "gemini"


class GeminiClient:
    """``LLMClient`` backed by Google Generative AI (Gemini)."""

    def __init__(
        self,
        *,
        model: str,
        embedding_model: str,
        api_key: str,
        retries: int = 2,
        backoff: float = 0.5,
        client: Any = None,
    ) -> None:
        self._model = model
        self._embedding_model = embedding_model
        self._retries = retries
        self._backoff = backoff
        self._client: Any = client if client is not None else self._build_client(api_key)

    @staticmethod
    def _build_client(api_key: str) -> Any:
        try:
            import google.generativeai as genai
        except ImportError as exc:  # pragma: no cover - environment-dependent
            raise LLMProviderError(
                "SDK 'google-generativeai' não instalado", provider=_PROVIDER
            ) from exc
        genai.configure(api_key=api_key)  # type: ignore[attr-defined]
        return genai

    def complete(
        self, prompt: str, *, temperature: float = 0.0, max_tokens: int | None = None
    ) -> str:
        def _op() -> str:
            model = self._client.GenerativeModel(self._model)
            config: dict[str, Any] = {"temperature": temperature}
            if max_tokens is not None:
                config["max_output_tokens"] = max_tokens
            response = model.generate_content(prompt, generation_config=config)
            text = response.text
            return "" if text is None else str(text)

        return call_with_retries(
            _op, provider=_PROVIDER, retries=self._retries, backoff=self._backoff
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        def _op() -> list[list[float]]:
            result = self._client.embed_content(model=self._embedding_model, content=texts)
            vectors = result["embedding"]
            return [[float(value) for value in vector] for vector in vectors]

        return call_with_retries(
            _op, provider=_PROVIDER, retries=self._retries, backoff=self._backoff
        )

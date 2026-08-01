"""Provider factory (Doc 06 §4, AI_ENGINEERING §8).

Selecting a provider is a Strategy resolved from ``Settings`` — switching
providers is a ``.env`` change, never a code change (NFR-005). Two roles:
``create_llm_client`` (generation, keyed by ``LLM_PROVIDER``) and
``create_embedding_client`` (retrieval, keyed by ``EMBEDDING_PROVIDER``).
"""

from __future__ import annotations

from pydantic import SecretStr

from app.llm.anthropic_client import AnthropicClient
from app.llm.errors import LLMProviderError
from app.llm.gemini_client import GeminiClient
from app.llm.ollama_client import OllamaClient
from app.llm.openai_client import OpenAIClient
from app.repositories.ports import LLMClient
from app.utils.config import Provider, Settings


def create_llm_client(settings: Settings) -> LLMClient:
    """Build the generation client from ``LLM_PROVIDER`` / ``LLM_MODEL``."""
    return _build_client(
        settings.llm_provider,
        model=settings.llm_model,
        embedding_model=settings.embedding_model,
        settings=settings,
    )


def create_embedding_client(settings: Settings) -> LLMClient:
    """Build the embedding client from ``EMBEDDING_PROVIDER`` / ``EMBEDDING_MODEL``."""
    return _build_client(
        settings.embedding_provider,
        model=settings.embedding_model,
        embedding_model=settings.embedding_model,
        settings=settings,
    )


def _build_client(
    provider: Provider, *, model: str, embedding_model: str, settings: Settings
) -> LLMClient:
    if provider == "openai":
        return OpenAIClient(
            model=model,
            embedding_model=embedding_model,
            api_key=_require_key(settings.openai_api_key, provider),
        )
    if provider == "gemini":
        return GeminiClient(
            model=model,
            embedding_model=embedding_model,
            api_key=_require_key(settings.gemini_api_key, provider),
        )
    if provider == "anthropic":
        return AnthropicClient(
            model=model,
            api_key=_require_key(settings.anthropic_api_key, provider),
        )
    if provider == "ollama":
        return OllamaClient(
            model=model,
            embedding_model=embedding_model,
            base_url=settings.ollama_base_url,
        )
    raise LLMProviderError(f"provider desconhecido: {provider}", provider=provider)


def _require_key(secret: SecretStr | None, provider: Provider) -> str:
    if secret is None:
        raise LLMProviderError(
            f"credencial ausente para o provider '{provider}' (configure no .env)",
            provider=provider,
        )
    return secret.get_secret_value()

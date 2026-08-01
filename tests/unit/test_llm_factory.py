"""Provider-switch tests for the LLM factory (Doc 06 §4, phase06 AC).

The factory is exercised with **fake SDK clients**: each adapter's
``_build_client`` is patched so no real vendor SDK is constructed and no network
call is made — the test asserts only that ``Settings`` selects the right adapter.
"""

from __future__ import annotations

import pytest
from pydantic import SecretStr

from app.llm import LLMProviderError, create_embedding_client, create_llm_client
from app.llm.anthropic_client import AnthropicClient
from app.llm.gemini_client import GeminiClient
from app.llm.ollama_client import OllamaClient
from app.llm.openai_client import OpenAIClient
from app.utils.config import Settings

_ADAPTERS = (OpenAIClient, GeminiClient, AnthropicClient, OllamaClient)


@pytest.fixture(autouse=True)
def _fake_sdk(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replace every adapter's SDK builder with a no-op fake client."""
    for cls in _ADAPTERS:
        monkeypatch.setattr(cls, "_build_client", staticmethod(lambda *a, **k: object()))


def _settings(**overrides: object) -> Settings:
    base: dict[str, object] = {
        "llm_provider": "openai",
        "llm_model": "gen-model",
        "embedding_provider": "openai",
        "embedding_model": "emb-model",
        "openai_api_key": SecretStr("k"),
        "gemini_api_key": SecretStr("k"),
        "anthropic_api_key": SecretStr("k"),
        "ollama_base_url": "http://localhost:11434",
        "memgraph_uri": "bolt://localhost:7687",
        "chroma_dir": ".chroma",
        "api_base_url": "http://localhost:8000",
    }
    base.update(overrides)
    return Settings(**base)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("provider", "expected"),
    [
        ("openai", OpenAIClient),
        ("gemini", GeminiClient),
        ("anthropic", AnthropicClient),
        ("ollama", OllamaClient),
    ],
)
def test_llm_provider_switch(provider: str, expected: type) -> None:
    client = create_llm_client(_settings(llm_provider=provider))
    assert isinstance(client, expected)


def test_llm_model_is_injected_from_settings() -> None:
    client = create_llm_client(_settings(llm_provider="openai", llm_model="gpt-xyz"))
    assert isinstance(client, OpenAIClient)
    assert client._model == "gpt-xyz"


def test_embedding_provider_is_independent_of_llm_provider() -> None:
    settings = _settings(llm_provider="anthropic", embedding_provider="openai")
    assert isinstance(create_llm_client(settings), AnthropicClient)
    assert isinstance(create_embedding_client(settings), OpenAIClient)


def test_missing_credential_raises_typed_error() -> None:
    with pytest.raises(LLMProviderError):
        create_llm_client(_settings(llm_provider="gemini", gemini_api_key=None))


def test_ollama_needs_no_api_key() -> None:
    client = create_llm_client(_settings(llm_provider="ollama"))
    assert isinstance(client, OllamaClient)

"""Adapter mapping and resilience tests (Doc 06 §4).

Each adapter is driven with an injected fake SDK client, so no network call or
installed vendor SDK is required. Coverage: request/response mapping for
``complete``/``embed``, retry-then-succeed and retry-exhausted paths, and the
Anthropic no-embeddings contract.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from app.llm.anthropic_client import AnthropicClient
from app.llm.errors import LLMProviderError
from app.llm.gemini_client import GeminiClient
from app.llm.ollama_client import OllamaClient
from app.llm.openai_client import OpenAIClient


class _FakeOpenAI:
    def __init__(self) -> None:
        self.last_kwargs: dict[str, Any] = {}
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._chat_create))
        self.embeddings = SimpleNamespace(create=self._embed_create)

    def _chat_create(self, **kwargs: Any) -> Any:
        self.last_kwargs = kwargs
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="resposta"))]
        )

    def _embed_create(self, **kwargs: Any) -> Any:
        count = len(kwargs["input"])
        return SimpleNamespace(data=[SimpleNamespace(embedding=[0.1, 0.2]) for _ in range(count)])


def test_openai_complete_and_embed_mapping() -> None:
    fake = _FakeOpenAI()
    client = OpenAIClient(model="m", embedding_model="e", api_key="k", client=fake, backoff=0)
    assert client.complete("oi", temperature=0.1, max_tokens=10) == "resposta"
    assert fake.last_kwargs["model"] == "m"
    assert fake.last_kwargs["messages"] == [{"role": "user", "content": "oi"}]
    assert client.embed(["a", "b"]) == [[0.1, 0.2], [0.1, 0.2]]


class _FakeGenai:
    def GenerativeModel(self, model: str) -> Any:
        def _generate(prompt: str, generation_config: dict[str, Any]) -> Any:
            return SimpleNamespace(text="g")

        return SimpleNamespace(generate_content=_generate)

    def embed_content(self, *, model: str, content: list[str]) -> dict[str, Any]:
        return {"embedding": [[0.5] for _ in content]}


def test_gemini_complete_and_embed_mapping() -> None:
    client = GeminiClient(
        model="m", embedding_model="e", api_key="k", client=_FakeGenai(), backoff=0
    )
    assert client.complete("oi") == "g"
    assert client.embed(["a", "b"]) == [[0.5], [0.5]]


class _FakeOllama:
    def chat(self, *, model: str, messages: list[Any], options: dict[str, Any]) -> dict[str, Any]:
        return {"message": {"content": "o"}}

    def embed(self, *, model: str, input: list[str]) -> dict[str, Any]:
        return {"embeddings": [[0.9] for _ in input]}


def test_ollama_complete_and_embed_mapping() -> None:
    client = OllamaClient(model="m", embedding_model="e", client=_FakeOllama(), backoff=0)
    assert client.complete("oi") == "o"
    assert client.embed(["a", "b"]) == [[0.9], [0.9]]


class _FakeAnthropic:
    def __init__(self) -> None:
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs: Any) -> Any:
        return SimpleNamespace(
            content=[
                SimpleNamespace(type="text", text="a1"),
                SimpleNamespace(type="tool_use", text="ignored"),
            ]
        )


def test_anthropic_complete_joins_text_blocks() -> None:
    client = AnthropicClient(model="m", api_key="k", client=_FakeAnthropic(), backoff=0)
    assert client.complete("oi") == "a1"


def test_anthropic_embed_raises_typed_error() -> None:
    client = AnthropicClient(model="m", api_key="k", client=_FakeAnthropic())
    with pytest.raises(LLMProviderError):
        client.embed(["a"])


class _Flaky:
    def __init__(self, fail_times: int) -> None:
        self.calls = 0
        self._fail_times = fail_times
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs: Any) -> Any:
        self.calls += 1
        if self.calls <= self._fail_times:
            raise RuntimeError("transient")
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="ok"))])


def test_retry_recovers_transient_failure() -> None:
    fake = _Flaky(fail_times=1)
    client = OpenAIClient(
        model="m", embedding_model="e", api_key="k", client=fake, retries=2, backoff=0
    )
    assert client.complete("x") == "ok"
    assert fake.calls == 2


def test_retry_exhausted_wraps_in_llm_provider_error() -> None:
    fake = _Flaky(fail_times=5)
    client = OpenAIClient(
        model="m", embedding_model="e", api_key="k", client=fake, retries=1, backoff=0
    )
    with pytest.raises(LLMProviderError):
        client.complete("x")
    assert fake.calls == 2

"""Unit tests for :mod:`app.utils.config`."""

from __future__ import annotations

import pytest
from pydantic import SecretStr, ValidationError

from app.utils.config import Settings

REQUIRED_ENV = {
    "LLM_PROVIDER": "openai",
    "LLM_MODEL": "gpt-4o-mini",
    "EMBEDDING_PROVIDER": "openai",
    "EMBEDDING_MODEL": "text-embedding-3-small",
    "MEMGRAPH_URI": "bolt://localhost:7687",
    "CHROMA_DIR": "/tmp/chroma",
    "API_BASE_URL": "http://localhost:8000",
}


def _set_env(monkeypatch: pytest.MonkeyPatch, env: dict[str, str]) -> None:
    for key, value in env.items():
        monkeypatch.setenv(key, value)


def test_loads_required_values_and_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_env(monkeypatch, REQUIRED_ENV)
    monkeypatch.setenv("OPENAI_API_KEY", "secret-123")

    settings = Settings(_env_file=None)

    assert settings.llm_provider == "openai"
    assert settings.llm_model == "gpt-4o-mini"
    assert settings.memgraph_uri == "bolt://localhost:7687"
    # non-sensitive tunables carry defaults
    assert settings.top_k_docs == 4
    assert settings.cypher_row_limit == 25
    assert settings.max_graph_hops == 2
    assert settings.log_level == "INFO"
    # secrets are wrapped and not echoed in repr
    assert isinstance(settings.openai_api_key, SecretStr)
    assert settings.openai_api_key.get_secret_value() == "secret-123"
    assert "secret-123" not in repr(settings)


def test_missing_required_variable_raises_clear_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    partial = {k: v for k, v in REQUIRED_ENV.items() if k != "LLM_MODEL"}
    for key in REQUIRED_ENV:
        monkeypatch.delenv(key, raising=False)
    _set_env(monkeypatch, partial)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert "llm_model" in str(exc_info.value).lower()


def test_invalid_provider_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_env(monkeypatch, {**REQUIRED_ENV, "LLM_PROVIDER": "not-a-provider"})

    with pytest.raises(ValidationError):
        Settings(_env_file=None)

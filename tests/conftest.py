"""Shared test fixtures."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from app.utils.config import Settings


@pytest.fixture(autouse=True)
def dummy_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Set fallback dummy environment variables for tests."""
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("LLM_MODEL", "fake-model")
    monkeypatch.setenv("EMBEDDING_PROVIDER", "openai")
    monkeypatch.setenv("EMBEDDING_MODEL", "fake-embed")
    monkeypatch.setenv("MEMGRAPH_URI", "bolt://localhost:7687")
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("API_BASE_URL", "http://localhost:8000")


@pytest.fixture
def make_settings(tmp_path: Path) -> Callable[..., Settings]:
    """Factory building a ``Settings`` with all required fields and a temp Chroma dir.

    Overrides (e.g. ``embedding_model=...``) let a test point two ``Settings`` at the
    same Chroma directory with different models to exercise the manifest guard.
    """

    def _make(**overrides: object) -> Settings:
        values: dict[str, object] = {
            "llm_provider": "openai",
            "llm_model": "fake-llm",
            "embedding_provider": "openai",
            "embedding_model": "fake-embed",
            "memgraph_uri": "bolt://localhost:7687",
            "chroma_dir": str(tmp_path / "chroma"),
            "api_base_url": "http://localhost:8000",
        }
        values.update(overrides)
        return Settings(**values)

    return _make

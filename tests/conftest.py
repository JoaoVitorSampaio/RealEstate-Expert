"""Shared test fixtures."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from app.utils.config import Settings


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

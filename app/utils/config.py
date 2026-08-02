"""Application configuration loaded from the environment via pydantic-settings.

Every key here mirrors ``.env.example`` (Doc 04 §4). Secrets, URIs and model
names are **never** hardcoded (CLAUDE.md): those fields are required and must
come from the environment. Only non-sensitive tunables (row limits, chunk
sizes, log level) carry defaults.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

Provider = Literal["openai", "gemini", "anthropic", "ollama"]


class Settings(BaseSettings):
    """Typed application settings, populated from environment / ``.env``."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- LLM (required: no hardcoded provider/model names) ---
    llm_provider: Provider = Field()
    llm_model: str = Field(min_length=1)
    embedding_provider: Provider = Field()
    embedding_model: str = Field(min_length=1)
    openai_api_key: SecretStr | None = Field(default=None)
    gemini_api_key: SecretStr | None = Field(default=None)
    anthropic_api_key: SecretStr | None = Field(default=None)
    ollama_base_url: str | None = Field(default=None)

    # --- Graph (required: no hardcoded URI) ---
    memgraph_uri: str = Field(min_length=1)
    memgraph_user: str | None = Field(default=None)
    memgraph_password: SecretStr | None = Field(default=None)

    # --- RAG ---
    chroma_dir: str = Field(min_length=1)
    top_k_docs: int = Field(default=4, ge=1)
    chunk_size: int = Field(default=800, ge=1)
    chunk_overlap: int = Field(default=120, ge=0)
    doc_score_threshold: float = Field(default=0.6, ge=0)

    # --- GraphRAG ---
    max_graph_hops: int = Field(default=2, ge=1)
    cypher_row_limit: int = Field(default=25, ge=1)

    # --- App ---
    log_level: str = Field(default="INFO")
    api_base_url: str = Field(min_length=1)


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings singleton (cached)."""
    # Required fields are populated from the environment / .env at runtime,
    # which the type checker cannot see — hence the call-arg suppression.
    return Settings()  # type: ignore[call-arg]

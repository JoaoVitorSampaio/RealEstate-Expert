"""LLM provider adapters and factory (outer ring, Doc 06 §4, Doc 00 §5).

Vendor SDK imports live **only** inside this package (architecture rule,
``prompts/phase06.json``). Application code depends on the ``LLMClient`` port
(``app/repositories/ports.py``), never on a concrete provider.
"""

from __future__ import annotations

from app.llm.errors import LLMProviderError
from app.llm.factory import create_embedding_client, create_llm_client

__all__ = ["LLMProviderError", "create_embedding_client", "create_llm_client"]

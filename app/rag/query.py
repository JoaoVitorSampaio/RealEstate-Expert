"""Intent-aware query reformulation (Doc 07 §3.1).

Pure (no ``chromadb``): rewrites the user question into a retrieval query using
the versioned prompt ``app/prompts/rag_query.md``. Falls back to the raw question
when the model returns nothing.
"""

from __future__ import annotations

import json

from app.models.intent import Intent
from app.repositories.ports import LLMClient
from app.utils.prompts import load_prompt

_PROMPT_FILE = "rag_query.md"


def reformulate_query(question: str, intent: Intent, reformulator: LLMClient) -> str:
    """Return a document-retrieval query for ``question`` under ``intent``."""
    prompt = (
        load_prompt(_PROMPT_FILE)
        .replace("<<INTENT>>", intent.name)
        .replace("<<SLOTS>>", json.dumps(intent.slots, ensure_ascii=False))
        .replace("<<QUESTION>>", question)
    )
    reply = reformulator.complete(prompt).strip()
    return reply or question

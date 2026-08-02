"""Document-type mapping (Doc 07 §2.3, §3.2).

Pure lookup tables — no ``chromadb`` here, so both the indexer (file → doc_type)
and the retriever (intent → doc_type filter) share them and they stay unit-testable.
"""

from __future__ import annotations

from pathlib import Path

from app.models.intent import IntentName

# Seed document (by filename stem) → controlled ``doc_type`` (Doc 07 §2.3).
DOC_TYPE_BY_FILE: dict[str, str] = {
    "mcmv_regras": "financing",
    "sbpe_regras": "financing",
    "lei_inquilinato_resumo": "legal",
    "regulamento_condominio_exemplo": "condominium",
    "plano_diretor_trechos": "zoning",
    "checklist_documentacao_compra": "guidance",
}

_DEFAULT_DOC_TYPE = "guidance"


def doc_type_for(filename: str) -> str:
    """Return the ``doc_type`` for a document filename (default ``guidance``)."""
    return DOC_TYPE_BY_FILE.get(Path(filename).stem, _DEFAULT_DOC_TYPE)


def is_known_document(filename: str) -> bool:
    """Whether ``filename`` has an explicit ``doc_type`` mapping."""
    return Path(filename).stem in DOC_TYPE_BY_FILE


# Intent → ``doc_type`` filter for retrieval (Doc 07 §3.2). Only the doc-RAG
# intents (Doc 06 §2, ``DOC_RAG_INTENTS``) appear here; others get no branch.
DOC_TYPE_BY_INTENT: dict[IntentName, list[str]] = {
    "financing_eligibility": ["financing"],
    "legal_question": ["legal", "condominium"],
    "investment_analysis": ["zoning", "guidance"],
    "profile_recommendation": ["financing", "guidance"],
}


def doc_types_for_intent(name: IntentName) -> list[str]:
    """Return the ``doc_type`` whitelist for an intent (empty ⇒ no doc branch)."""
    return DOC_TYPE_BY_INTENT.get(name, [])

"""Unit tests for the chromadb-free RAG helpers (chunking, doc_types, query)."""

from __future__ import annotations

from app.models.intent import Intent
from app.rag.chunking import chunk_markdown
from app.rag.doc_types import doc_type_for, doc_types_for_intent
from app.rag.query import reformulate_query
from tests.fakes import FakeLLMClient


def test_chunk_prepends_breadcrumb_and_tracks_sections() -> None:
    md = "# Guia\n\n## Seção A\n\ntexto a.\n\n## Seção B\n\ntexto b."
    chunks = chunk_markdown(md, chunk_size=800, chunk_overlap=120)

    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))
    assert any(c.section == "Seção A" and c.text.startswith("Guia > Seção A") for c in chunks)
    assert any(c.section == "Seção B" for c in chunks)


def test_small_document_yields_single_chunk() -> None:
    chunks = chunk_markdown("# T\n\nsó isso.", chunk_size=800, chunk_overlap=120)
    assert len(chunks) == 1
    assert chunks[0].section == "T"


def test_long_body_splits_into_bounded_chunks_with_overlap() -> None:
    body = " ".join(f"frase{i}." for i in range(400))
    chunks = chunk_markdown(f"# T\n\n{body}", chunk_size=200, chunk_overlap=40)

    assert len(chunks) > 1
    # base size + overlap + short breadcrumb — never wildly larger than chunk_size.
    assert all(len(c.text) <= 200 + 40 + 16 for c in chunks)


def test_doc_type_mapping_covers_the_six_seed_docs() -> None:
    assert doc_type_for("mcmv_regras.md") == "financing"
    assert doc_type_for("sbpe_regras.md") == "financing"
    assert doc_type_for("lei_inquilinato_resumo.md") == "legal"
    assert doc_type_for("regulamento_condominio_exemplo.md") == "condominium"
    assert doc_type_for("plano_diretor_trechos.md") == "zoning"
    assert doc_type_for("checklist_documentacao_compra.md") == "guidance"
    assert doc_type_for("arquivo_desconhecido.md") == "guidance"  # default


def test_intent_doc_type_filter() -> None:
    assert doc_types_for_intent("financing_eligibility") == ["financing"]
    assert doc_types_for_intent("legal_question") == ["legal", "condominium"]
    assert doc_types_for_intent("investment_analysis") == ["zoning", "guidance"]
    assert doc_types_for_intent("search_near_poi") == []  # non-doc intent


def test_reformulation_uses_llm_and_feeds_it_the_question() -> None:
    llm = FakeLLMClient(responses=["regras e limites do programa Minha Casa Minha Vida"])
    intent = Intent(name="financing_eligibility", slots={"program": "Minha Casa Minha Vida"})

    out = reformulate_query("Esse imóvel aceita o MCMV?", intent, llm)

    assert out == "regras e limites do programa Minha Casa Minha Vida"
    assert "Esse imóvel aceita o MCMV?" in llm.prompts[0]
    assert "financing_eligibility" in llm.prompts[0]


def test_reformulation_falls_back_to_raw_question_when_empty() -> None:
    llm = FakeLLMClient(responses=[""])
    intent = Intent(name="legal_question", slots={})
    assert reformulate_query("Posso rescindir antes do prazo?", intent, llm) == (
        "Posso rescindir antes do prazo?"
    )

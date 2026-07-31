# -*- coding: utf-8 -*-
"""Testes do fallback de extração por descrição.

Rodar:  python -m pytest scrap/tests/test_enrich_from_description.py
(scrap/ está fora do quality gate do app — ADR-009 — mas o fallback é código de
curadoria de dado e merece cobertura própria.)
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "scrapping"))

from enrich_from_description import (  # noqa: E402
    enrich_record,
    extract_fields_from_text,
)


def test_extrai_contagens_com_numeral_e_por_extenso():
    txt = "Apartamento com 02 quartos, sendo 1 suíte, 2 banheiros e 1 vaga de garagem."
    got = extract_fields_from_text(txt)
    assert got["quartos"] == "2"
    assert got["suites"] == "1"
    assert got["banheiros"] == "2"
    assert got["garagens"] == "1"


def test_extrai_dormitorios_por_extenso():
    got = extract_fields_from_text("Imóvel com dois dormitórios amplos.")
    assert got["quartos"] == "2"


def test_area_privativa_e_total_rotuladas():
    txt = "Área privativa de 75m² e área total 92 m²."
    got = extract_fields_from_text(txt)
    assert got["area_util"] == "75"
    assert got["area_total"] == "92"


def test_area_nua_unica_vira_area_util():
    got = extract_fields_from_text("Excelente apto de 48 m² no 2º andar.")
    assert got["area_util"] == "48"


def test_area_nua_ambigua_nao_preenche():
    # duas medidas diferentes sem rótulo -> não arrisca
    got = extract_fields_from_text("São 60 m² no piso 1 e 40 m² no mezanino.")
    assert "area_util" not in got


def test_contagem_ambigua_nao_preenche():
    got = extract_fields_from_text("Opções de 2 quartos ou 3 quartos disponíveis.")
    assert "quartos" not in got


def test_mencao_qualitativa_sem_numero_nao_preenche():
    got = extract_fields_from_text("Apartamento com suíte e varanda gourmet.")
    assert "suites" not in got
    assert "quartos" not in got


def test_enrich_record_nao_sobrescreve_existente():
    rec = {"quartos": "3", "banheiros": "", "descricao_completa": "2 quartos, 2 banheiros"}
    filled = enrich_record(rec)
    assert rec["quartos"] == "3"          # preservado
    assert rec["banheiros"] == "2"        # recuperado
    assert filled == ["banheiros"]
    assert rec["_enriched_fields"] == ["banheiros"]


def test_enrich_record_sem_descricao_nao_faz_nada():
    rec = {"quartos": "", "descricao_completa": ""}
    assert enrich_record(rec) == []
    assert "_enriched_fields" not in rec


def test_extractor_plugavel():
    # técnica de extração injetável (ex.: LLM) — o contrato é dict[str, str]
    def fake_llm(_desc: str) -> dict[str, str]:
        return {"quartos": "9"}

    rec = {"quartos": None, "descricao_completa": "qualquer coisa"}
    enrich_record(rec, extractor=fake_llm)
    assert rec["quartos"] == "9"

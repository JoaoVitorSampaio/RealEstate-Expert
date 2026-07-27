# -*- coding: utf-8 -*-
"""Fallback de extração: recupera características ausentes a partir do texto livre.

Contexto (ADR-009): muitos anunciantes não preenchem os campos estruturados da
plataforma (quartos, banheiros, área, vagas) e colocam esses dados apenas na
``descricao_completa``. O scraper padrão mapeia só os seletores HTML estruturados
e, por isso, deixa esses campos nulos. Este módulo faz uma **segunda passada**:

    1. Olha o dicionário de características já extraídas do anúncio.
    2. Detecta campos importantes vazios (quartos, banheiros, area_util, garagens,
       suites, area_total).
    3. Lê a ``descricao_completa`` e tenta preencher só o que faltou.

Decisão de técnica (ver ADR-009 / data/SOURCES.md): a extração padrão é
**determinística por regex/NLP** — sem custo de API, sem chave, reprodutível e
auditável, o que é o requisito de um dado-semente. A técnica é *plugável*: qualquer
``Extractor`` (ex.: um extrator baseado em LLM) pode ser injetado em
``enrich_record`` / ``enrich_dataset`` sem tocar no restante do pipeline.

Princípios:
    * Nunca sobrescreve um valor já presente — só preenche vazios.
    * Conservador: na dúvida, não preenche (um nulo é melhor que um dado errado
      alimentando o Knowledge Graph).
    * Marca a proveniência: cada campo recuperado é registrado em
      ``record["_enriched_fields"]`` para manter a auditoria honesta.

Uso (standalone, gera um JSON enriquecido + relatório):
    python scrap/src/scrapping/enrich_from_description.py
    python scrap/src/scrapping/enrich_from_description.py --in bruto.json --out enriquecido.json
"""

from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter
from typing import Callable

# Campos-alvo do fallback. Núcleo = dirige o KG; secundários = complementares.
CORE_FIELDS = ("quartos", "banheiros", "area_util", "garagens")
SECONDARY_FIELDS = ("suites", "area_total")
TARGET_FIELDS = CORE_FIELDS + SECONDARY_FIELDS

# Numerais por extenso (1..10) frequentes nas descrições ("dois quartos").
_WORD_NUM = {
    "um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "três": 3, "quatro": 4,
    "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10,
}
_NUM = r"(\d{1,3}|" + "|".join(_WORD_NUM) + r")"


def _to_num(token: str) -> int | None:
    """Converte '02' ou 'dois' -> 2. Retorna None se não reconhecer."""
    token = token.strip().lower()
    if token.isdigit():
        return int(token)
    return _WORD_NUM.get(token)


# ── Padrões de contagem (numeral + substantivo) ───────────────────────────────
# Todos exigem um numeral explícito antes do substantivo: evita falsos positivos
# de menções qualitativas ("apartamento com suíte", sem quantidade).
_PATTERNS_COUNT: dict[str, re.Pattern[str]] = {
    "quartos": re.compile(rf"{_NUM}\s*(?:quartos?|dormit[óo]rios?|dorm\b)", re.IGNORECASE),
    "suites": re.compile(rf"{_NUM}\s*su[íi]tes?\b", re.IGNORECASE),
    "banheiros": re.compile(rf"{_NUM}\s*(?:banheiros?|wc\b|lavabos?)", re.IGNORECASE),
    "garagens": re.compile(
        rf"{_NUM}\s*(?:vagas?|garagens?)(?:\s+(?:de\s+|na\s+)?garagem)?", re.IGNORECASE
    ),
}

# ── Padrões de área (número + m²), rotulados por contexto ──────────────────────
_AREA_NUM = r"(\d{1,4}(?:[.,]\d{1,2})?)"
_PAT_AREA_UTIL = re.compile(
    rf"{_AREA_NUM}\s*m[²2]\s*(?:de\s*)?(?:área\s*)?(?:privativ[ao]|[úu]til)"
    rf"|área\s*(?:privativa|[úu]til)\s*(?:de\s*)?{_AREA_NUM}\s*m[²2]",
    re.IGNORECASE,
)
_PAT_AREA_TOTAL = re.compile(
    rf"{_AREA_NUM}\s*m[²2]\s*(?:de\s*)?(?:área\s*)?total"
    rf"|área\s*total\s*(?:de\s*)?{_AREA_NUM}\s*m[²2]",
    re.IGNORECASE,
)
# Área "nua" (X m² sem rótulo) — usada só como último recurso para area_util.
_PAT_AREA_BARE = re.compile(rf"{_AREA_NUM}\s*m[²2]\b", re.IGNORECASE)


def _first_area(match: re.Match[str]) -> str | None:
    """Extrai o primeiro grupo numérico não-nulo de um match de área."""
    for g in match.groups():
        if g:
            return g.replace(",", ".")
    return None


Extractor = Callable[[str], dict[str, str]]


def extract_fields_from_text(desc: str) -> dict[str, str]:
    """Extrator padrão (regex/NLP determinístico).

    Retorna apenas os campos que conseguiu inferir com confiança, como *strings*
    no mesmo formato cru do scraper (ex.: ``{"quartos": "2", "area_util": "48"}``),
    de modo que ``normalize_to_csv`` os consuma sem alteração.
    """
    if not desc:
        return {}
    found: dict[str, str] = {}

    for field, pattern in _PATTERNS_COUNT.items():
        # Considera confiável apenas quando todas as menções concordam num único
        # valor (evita "2 ou 3 quartos" e listas ambíguas).
        values = {v for m in pattern.finditer(desc) if (v := _to_num(m.group(1))) is not None}
        if len(values) == 1:
            found[field] = str(next(iter(values)))

    if (m := _PAT_AREA_UTIL.search(desc)) and (v := _first_area(m)):
        found["area_util"] = v
    if (m := _PAT_AREA_TOTAL.search(desc)) and (v := _first_area(m)):
        found["area_total"] = v
    # area_util nua: só se não houve rótulo e existir exatamente uma medida no texto.
    if "area_util" not in found:
        bare = {v for mm in _PAT_AREA_BARE.finditer(desc) if (v := _first_area(mm))}
        if len(bare) == 1:
            found["area_util"] = next(iter(bare))

    return found


def _is_empty(value: object) -> bool:
    """Um campo está vazio quando ausente, None ou string em branco."""
    return value is None or (isinstance(value, str) and not value.strip())


def enrich_record(
    record: dict,
    extractor: Extractor = extract_fields_from_text,
    fields: tuple[str, ...] = TARGET_FIELDS,
) -> list[str]:
    """Preenche, in-place, os campos-alvo vazios de ``record`` usando a descrição.

    Retorna a lista de campos efetivamente recuperados. Não sobrescreve valores
    existentes e registra a proveniência em ``record["_enriched_fields"]``.
    """
    missing = [f for f in fields if _is_empty(record.get(f))]
    if not missing:
        return []

    inferred = extractor(record.get("descricao_completa") or "")
    filled: list[str] = []
    for field in missing:
        if field in inferred:
            record[field] = inferred[field]
            filled.append(field)

    if filled:
        prov = record.setdefault("_enriched_fields", [])
        for field in filled:
            if field not in prov:
                prov.append(field)
    return filled


def enrich_dataset(
    data: list[dict],
    extractor: Extractor = extract_fields_from_text,
    fields: tuple[str, ...] = TARGET_FIELDS,
) -> Counter:
    """Enriquece a lista inteira in-place. Retorna a contagem por campo recuperado."""
    recovered: Counter = Counter()
    for record in data:
        for field in enrich_record(record, extractor=extractor, fields=fields):
            recovered[field] += 1
    return recovered


# ── CLI ───────────────────────────────────────────────────────────────────────
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
_DEFAULT_IN = os.path.join(_ROOT, "scrap", "imoveis_joao_pessoa.json")
_DEFAULT_OUT = os.path.join(_ROOT, "scrap", "imoveis_joao_pessoa.enriched.json")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="src", default=_DEFAULT_IN, help="JSON bruto de entrada")
    parser.add_argument("--out", dest="dst", default=_DEFAULT_OUT, help="JSON enriquecido de saída")
    args = parser.parse_args()

    with open(args.src, encoding="utf-8") as f:
        data = json.load(f)

    before = {
        field: sum(1 for o in data if _is_empty(o.get(field))) for field in TARGET_FIELDS
    }
    recovered = enrich_dataset(data)
    after = {
        field: sum(1 for o in data if _is_empty(o.get(field))) for field in TARGET_FIELDS
    }

    with open(args.dst, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    total = len(data)
    print(f"Registros: {total}  |  saída: {os.path.relpath(args.dst, _ROOT)}\n")
    print(f"{'campo':12s} {'vazios antes':>12s} {'recuperados':>12s} {'vazios depois':>14s}")
    for field in TARGET_FIELDS:
        tag = "  (núcleo)" if field in CORE_FIELDS else ""
        print(f"{field:12s} {before[field]:12d} {recovered.get(field, 0):12d} {after[field]:14d}{tag}")
    print(f"\nTotal de campos recuperados do texto livre: {sum(recovered.values())}")


if __name__ == "__main__":
    main()

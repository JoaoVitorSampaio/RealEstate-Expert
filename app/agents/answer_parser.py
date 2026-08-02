"""Output parser for Expert Agent LLM generation (Doc 08 §3).

Parses formatted section blocks into a typed ``GroundedAnswer`` object.
"""

from __future__ import annotations

import re
from typing import Literal

from app.models.evidence import GroundedAnswer, Trace


def parse_answer(raw_text: str, trace: Trace | None = None) -> GroundedAnswer | None:
    """Parse raw LLM response text into GroundedAnswer, returning None on parse failure."""
    if not raw_text or not raw_text.strip():
        return None

    # Section regex patterns
    resp_match = re.search(
        r"Resposta:\s*(.*?)(?=\n(?:Entidades|Relacionamentos|Caminho|Nível)|$)",
        raw_text,
        re.DOTALL | re.IGNORECASE,
    )
    ent_match = re.search(
        r"Entidades utilizadas:\s*(.*?)(?=\n(?:Relacionamentos|Caminho|Nível)|$)",
        raw_text,
        re.DOTALL | re.IGNORECASE,
    )
    rel_match = re.search(
        r"Relacionamentos utilizados:\s*(.*?)(?=\n(?:Caminho|Nível)|$)",
        raw_text,
        re.DOTALL | re.IGNORECASE,
    )
    path_match = re.search(
        r"Caminho no grafo:\s*(.*?)(?=\n(?:Nível)|$)",
        raw_text,
        re.DOTALL | re.IGNORECASE,
    )
    conf_match = re.search(
        r"Nível de confiança:\s*(Alto|Médio|Medio|Baixo)\s*(?:[—\-:\s]\s*(.*))?$",
        raw_text,
        re.IGNORECASE | re.MULTILINE,
    )

    if not resp_match or not conf_match:
        return None

    text = resp_match.group(1).strip()
    if not text:
        return None

    conf_str = conf_match.group(1).capitalize()
    if conf_str == "Medio":
        conf_str = "Médio"
    confidence = cast_confidence(conf_str)
    confidence_reason = (conf_match.group(2) or "").strip()

    entities_used = _split_lines_or_bullets(ent_match.group(1) if ent_match else "")
    relationships_used = _split_lines_or_bullets(rel_match.group(1) if rel_match else "")
    graph_paths = _split_lines_or_bullets(path_match.group(1) if path_match else "")

    # Extract [D#] document sources from text and entities
    sources = sorted(set(re.findall(r"\[D\d+\][^\n,;]*", raw_text)))

    return GroundedAnswer(
        text=text,
        entities_used=entities_used,
        relationships_used=relationships_used,
        graph_paths=graph_paths,
        confidence=confidence,
        confidence_reason=confidence_reason,
        sources=sources,
        trace=trace,
    )


def cast_confidence(val: str) -> Literal["Alto", "Médio", "Baixo"]:
    if val in ("Alto", "Médio", "Baixo"):
        return val  # type: ignore[return-value]
    return "Baixo"


def _split_lines_or_bullets(raw: str) -> list[str]:
    if not raw or not raw.strip():
        return []
    cleaned = raw.strip()
    if cleaned.lower() in ("nenhum", "nenhuma", "nenhum caminho", "n/a", "-"):
        return []
    items: list[str] = []
    for line in cleaned.splitlines():
        line = line.strip()
        if line:
            # Strip leading bullet dashes or numbers
            line = re.sub(r"^[\*\-\•\d+\.]+\s*", "", line).strip()
            if line and line.lower() not in ("nenhum", "nenhuma", "n/a"):
                items.append(line)
    return items

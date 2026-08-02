"""Cypher validation gate (Doc 06 §3.3) — the safety-critical anti-injection core.

Every query, whether template-derived or LLM-generated, passes through
``validate`` before execution. Failures raise a typed ``CypherValidationError``;
on success the (possibly LIMIT-/depth-adjusted) query string is returned.

The five checks (Doc 06 §3.3):
  1. read-only — first token ∈ {MATCH, OPTIONAL}; no write/DDL/procedure clause;
  2. schema whitelist — every ``:Label`` / ``[:REL_TYPE]`` exists in the schema;
  3. LIMIT — appended when absent; any explicit LIMIT capped at ``row_limit``;
  4. params only — no inline string literals in LLM-generated queries (templates
     may carry code-defined literals);
  5. depth guard — variable-length patterns capped at ``*1..MAX_DEPTH``.
"""

from __future__ import annotations

import re
from typing import Literal

from app.repositories.ports import GraphSchema

MAX_VARLEN_DEPTH = 3

_FORBIDDEN = ("CREATE", "MERGE", "DELETE", "DETACH", "SET", "REMOVE", "DROP", "CALL", "LOAD")
_ALLOWED_FIRST_TOKENS = ("MATCH", "OPTIONAL")

ValidationReason = Literal[
    "not_read_only",
    "forbidden_clause",
    "unknown_label",
    "unknown_relationship",
    "unknown_property",
    "inline_literal",
]

Source = Literal["template", "llm"]

# ``:Type`` tokens (labels PascalCase, rel types UPPER_SNAKE); lowercase map keys
# like ``{name: ...}`` are excluded because they start lowercase.
_TYPE_RE = re.compile(r":\s*([A-Z]\w*)")
# rel types inside ``[...]`` including ``|`` alternations, e.g. [:PART_OF|HAS_AMENITY*1..2]
_BRACKET_RE = re.compile(r"\[([^\]]*)\]")
_REL_TOKEN_RE = re.compile(r"[A-Z][A-Z0-9_]*")
_DOT_PROP_RE = re.compile(r"\.\s*([a-z_]\w*)", re.IGNORECASE)
_MAP_BLOCK_RE = re.compile(r"\{([^}]*)\}")
_MAP_KEY_RE = re.compile(r"([A-Za-z_]\w*)\s*:")
_STRING_LITERAL_RE = re.compile(r"'[^']*'|\"[^\"]*\"")
_LIMIT_NUM_RE = re.compile(r"\bLIMIT\s+(\d+)\b", re.IGNORECASE)
_VARLEN_RE = re.compile(r"\*\s*(\d+)?\s*\.\.\s*(\d+)")


class CypherValidationError(ValueError):
    """A query failed a validation check (Doc 06 §3.3)."""

    def __init__(self, reason: ValidationReason, message: str) -> None:
        super().__init__(message)
        self.reason: ValidationReason = reason


def validate(
    cypher: str,
    schema: GraphSchema,
    *,
    row_limit: int,
    source: Source = "template",
) -> str:
    """Validate and normalize ``cypher``; raise ``CypherValidationError`` on failure."""
    query = cypher.strip().rstrip(";").strip()

    _check_read_only(query)
    if source == "llm":
        _check_no_inline_literals(query)
    _check_schema(query, schema)

    query = _cap_variable_length(query)
    query = _enforce_limit(query, row_limit)
    return query


def _check_read_only(query: str) -> None:
    first = query.split(None, 1)[0].upper() if query.split() else ""
    if first not in _ALLOWED_FIRST_TOKENS:
        raise CypherValidationError(
            "not_read_only", f"consulta deve começar com MATCH/OPTIONAL (recebido: {first!r})"
        )
    for keyword in _FORBIDDEN:
        if re.search(rf"\b{keyword}\b", query, re.IGNORECASE):
            raise CypherValidationError(
                "forbidden_clause", f"cláusula proibida detectada: {keyword}"
            )


def _check_no_inline_literals(query: str) -> None:
    if _STRING_LITERAL_RE.search(query):
        raise CypherValidationError(
            "inline_literal", "literais de string proibidos no fallback (use $params)"
        )


def _check_schema(query: str, schema: GraphSchema) -> None:
    labels = set(schema.labels)
    rel_types = set(schema.relationship_types)
    props = set(schema.property_keys)

    type_tokens: set[str] = set()
    # Match labels and relationship types specified after ':' (starts with uppercase [A-Z])
    for colon_match in re.findall(r":\s*([A-Z]\w*(?:\s*\|\s*[A-Z]\w*)*)", query):
        for token in colon_match.split("|"):
            token = token.strip()
            if token:
                type_tokens.add(token)

    for token in type_tokens:
        if token in labels or token in rel_types:
            continue
        if token == token.upper():  # UPPER_SNAKE → relationship type
            raise CypherValidationError(
                "unknown_relationship", f"tipo de relacionamento desconhecido: {token}"
            )
        raise CypherValidationError("unknown_label", f"label desconhecido: {token}")

    used_props = set(_DOT_PROP_RE.findall(query)) | _map_keys(query)
    for prop in used_props:
        if prop not in props:
            raise CypherValidationError("unknown_property", f"propriedade desconhecida: {prop}")


def _map_keys(query: str) -> set[str]:
    # Map keys are identifiers before ':' *inside* ``{...}`` blocks; node/rel label
    # references (``p:Property``, ``r:NEAR``) live in ``()``/``[]``, never in ``{}``.
    keys: set[str] = set()
    for block in _MAP_BLOCK_RE.findall(query):
        keys.update(_MAP_KEY_RE.findall(block))
    return keys


def _cap_variable_length(query: str) -> str:
    def _cap(match: re.Match[str]) -> str:
        low = match.group(1) or "1"
        high = int(match.group(2))
        return f"*{low}..{min(high, MAX_VARLEN_DEPTH)}"

    return _VARLEN_RE.sub(_cap, query)


def _enforce_limit(query: str, row_limit: int) -> str:
    if _LIMIT_NUM_RE.search(query):
        return _LIMIT_NUM_RE.sub(
            lambda m: f"LIMIT {min(int(m.group(1)), row_limit)}", query
        )
    if re.search(r"\bLIMIT\b", query, re.IGNORECASE):
        return query  # LIMIT $param — leave as-is
    return f"{query} LIMIT {row_limit}"

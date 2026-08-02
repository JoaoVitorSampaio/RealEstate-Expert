"""Schema-constrained LLM Cypher fallback (Doc 06 §3.2/§3.3).

Used when no template matches. The prompt (``app/prompts/cypher_gen.md``) is fed
the live schema whitelist, the question and the intent, and must return a JSON
``{"cypher", "params"}`` object. Output is validated (LLM source) exactly like a
template; a rejected query triggers **one** regeneration with the validator's
error appended, and a second failure yields ``None`` (the retriever then marks
the evidence ``not_found``).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from app.graph.validator import CypherValidationError, validate
from app.models.intent import Intent
from app.repositories.ports import GraphSchema, LLMClient
from app.utils.prompts import load_prompt


@dataclass(frozen=True)
class GeneratedCypher:
    """A validated, schema-constrained fallback query and its params."""

    cypher: str
    params: dict[str, Any] = field(default_factory=dict)


class CypherGenerator:
    """LLM fallback that emits a validated read query when no template matches."""

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm
        self._prompt = load_prompt("cypher_gen.md")

    def generate(
        self, question: str, intent: Intent, schema: GraphSchema, *, row_limit: int
    ) -> GeneratedCypher | None:
        prompt = self._build_prompt(question, intent, schema)
        completion = self._llm.complete(prompt, temperature=0.0)
        result, error = self._attempt(completion, schema, row_limit)
        if result is not None:
            return result

        retry_prompt = (
            f"{prompt}\n\nSua consulta anterior foi rejeitada ({error}). "
            "Gere uma nova consulta corrigindo o problema."
        )
        completion = self._llm.complete(retry_prompt, temperature=0.0)
        result, _ = self._attempt(completion, schema, row_limit)
        return result

    def _attempt(
        self, raw: str, schema: GraphSchema, row_limit: int
    ) -> tuple[GeneratedCypher | None, str]:
        parsed = self._parse(raw)
        if parsed is None:
            return None, "resposta não é um JSON {cypher, params} válido"
        cypher, params = parsed
        try:
            validated = validate(cypher, schema, row_limit=row_limit, source="llm")
        except CypherValidationError as exc:
            return None, str(exc)
        return GeneratedCypher(cypher=validated, params=params), ""

    def _build_prompt(self, question: str, intent: Intent, schema: GraphSchema) -> str:
        whitelist = (
            f"Labels: {', '.join(schema.labels)}\n"
            f"Relationship types: {', '.join(schema.relationship_types)}\n"
            f"Properties: {', '.join(schema.property_keys)}"
        )
        return (
            self._prompt.replace("<<SCHEMA_WHITELIST>>", whitelist)
            .replace("<<INTENT>>", intent.name)
            .replace("<<QUESTION>>", question)
        )

    @staticmethod
    def _parse(raw: str) -> tuple[str, dict[str, Any]] | None:
        try:
            start, end = raw.index("{"), raw.rindex("}") + 1
            data = json.loads(raw[start:end])
        except (ValueError, json.JSONDecodeError):
            return None
        if not isinstance(data, dict):
            return None
        cypher = data.get("cypher")
        if not isinstance(cypher, str) or not cypher.strip():
            return None
        params = data.get("params")
        return cypher, params if isinstance(params, dict) else {}

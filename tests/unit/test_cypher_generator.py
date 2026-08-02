"""Cypher fallback generator tests (Doc 06 §3.2/§3.3)."""

from __future__ import annotations

from app.graph.cypher_generator import CypherGenerator
from app.models.intent import Intent
from app.repositories.ports import GraphSchema
from tests.fakes import FakeLLMClient

_SCHEMA = GraphSchema(
    labels=["Property"],
    relationship_types=["LOCATED_IN"],
    property_keys=["price_rent", "pets_allowed"],
)
_INTENT = Intent(name="general_search", slots={})

_VALID = (
    '{"cypher": "MATCH (p:Property) WHERE p.price_rent <= $budget RETURN p", '
    '"params": {"budget": 2000}}'
)
_UNKNOWN_LABEL = '{"cypher": "MATCH (x:Dragon) RETURN x", "params": {}}'
_INLINE_LITERAL = (
    '{"cypher": "MATCH (p:Property) WHERE p.pets_allowed = \'sim\' RETURN p", "params": {}}'
)


def _gen(*responses: str) -> tuple[CypherGenerator, FakeLLMClient]:
    fake = FakeLLMClient(responses=list(responses))
    return CypherGenerator(fake), fake


def test_valid_generation_is_validated_and_returned() -> None:
    generator, fake = _gen(_VALID)
    result = generator.generate("perto e barato", _INTENT, _SCHEMA, row_limit=25)
    assert result is not None
    assert result.cypher.endswith("LIMIT 25")
    assert result.params == {"budget": 2000}
    assert fake.calls == 1


def test_rejected_then_regenerated_once() -> None:
    generator, fake = _gen(_UNKNOWN_LABEL, _VALID)
    result = generator.generate("q", _INTENT, _SCHEMA, row_limit=25)
    assert result is not None
    assert fake.calls == 2


def test_inline_literal_rejected_on_llm_path() -> None:
    generator, fake = _gen(_INLINE_LITERAL, _VALID)
    result = generator.generate("q", _INTENT, _SCHEMA, row_limit=25)
    assert result is not None  # recovered on the single regeneration
    assert fake.calls == 2


def test_two_failures_return_none() -> None:
    generator, fake = _gen(_UNKNOWN_LABEL, _UNKNOWN_LABEL)
    assert generator.generate("q", _INTENT, _SCHEMA, row_limit=25) is None
    assert fake.calls == 2


def test_unparseable_response_returns_none() -> None:
    generator, _ = _gen("não sei fazer isso", "ainda não sei")
    assert generator.generate("q", _INTENT, _SCHEMA, row_limit=25) is None

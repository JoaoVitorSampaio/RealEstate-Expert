"""Exhaustive suite for the Cypher validator (Doc 11 §2.1 — safety-critical).

Covers: every forbidden clause (upper/lower/mixed, mid-query), unknown label,
unknown relationship type, unknown property, missing/oversized LIMIT, inline
user literal on the LLM path, over-deep variable-length pattern, and that valid
read queries pass.
"""

from __future__ import annotations

import pytest

from app.graph.validator import CypherValidationError, validate
from app.repositories.ports import GraphSchema

_SCHEMA = GraphSchema(
    labels=[
        "Property", "Apartment", "House", "Land", "Neighborhood", "City",
        "Condominium", "Builder", "School", "Hospital", "ShoppingMall", "Park",
        "Beach", "University", "BusLine", "FinancingProgram", "Bank", "Amenity",
        "UserProfile",
    ],
    relationship_types=[
        "LOCATED_IN", "BELONGS_TO", "PART_OF", "BUILT_BY", "HAS_AMENITY", "NEAR",
        "SERVED_BY", "ACCEPTS", "OFFERED_BY", "PREFERS_NEIGHBORHOOD", "WORKS_IN",
        "INTERESTED_IN",
    ],
    property_keys=[
        "id", "title", "transaction", "price_sale", "price_rent", "area_m2",
        "bedrooms", "bathrooms", "parking_spots", "pets_allowed",
        "accepts_financing", "name", "security_index", "mobility_index",
        "infrastructure_index", "avg_price_m2_sale", "appreciation_rate_yoy",
        "acronym", "distance_m", "walk_minutes", "budget_max", "transaction_goal",
        "has_pet", "max_property_value", "weight", "reputation_score", "category",
    ],
)


def _validate(cypher: str, *, source: str = "template") -> str:
    return validate(cypher, _SCHEMA, row_limit=25, source=source)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "clause",
    [
        "CREATE (x)", "MERGE (x)", "DELETE p", "DETACH DELETE p", "SET p.x = 1",
        "REMOVE p.x", "DROP INDEX", "CALL db.labels()", "LOAD CSV FROM 'x' AS r",
        "create (x)", "Set p.x = 1", "DeLeTe p",
    ],
)
def test_forbidden_clause_mid_query_rejected(clause: str) -> None:
    with pytest.raises(CypherValidationError) as exc:
        _validate(f"MATCH (p:Property) {clause} RETURN p")
    assert exc.value.reason == "forbidden_clause"


def test_write_as_first_token_rejected() -> None:
    with pytest.raises(CypherValidationError) as exc:
        _validate("CREATE (n:Property) RETURN n")
    assert exc.value.reason == "not_read_only"


def test_non_match_first_token_rejected() -> None:
    with pytest.raises(CypherValidationError) as exc:
        _validate("RETURN 1")
    assert exc.value.reason == "not_read_only"


def test_unknown_label_rejected() -> None:
    with pytest.raises(CypherValidationError) as exc:
        _validate("MATCH (p:Unicorn) RETURN p")
    assert exc.value.reason == "unknown_label"


def test_unknown_relationship_rejected() -> None:
    with pytest.raises(CypherValidationError) as exc:
        _validate("MATCH (p:Property)-[:FLIES_TO]->(n:Neighborhood) RETURN p")
    assert exc.value.reason == "unknown_relationship"


def test_unknown_property_rejected() -> None:
    with pytest.raises(CypherValidationError) as exc:
        _validate("MATCH (p:Property) WHERE p.wingspan = 1 RETURN p")
    assert exc.value.reason == "unknown_property"


def test_missing_limit_is_appended() -> None:
    result = _validate("MATCH (p:Property) RETURN p")
    assert result.endswith("LIMIT 25")


def test_explicit_limit_within_cap_preserved() -> None:
    result = _validate("MATCH (p:Property) RETURN p LIMIT 10")
    assert "LIMIT 10" in result


def test_oversized_limit_is_capped() -> None:
    result = _validate("MATCH (p:Property) RETURN p LIMIT 9999")
    assert "LIMIT 25" in result
    assert "9999" not in result


def test_param_limit_left_untouched() -> None:
    result = _validate("MATCH (p:Property) RETURN p LIMIT $row_limit")
    assert "LIMIT $row_limit" in result


def test_inline_literal_rejected_on_llm_path() -> None:
    with pytest.raises(CypherValidationError) as exc:
        _validate("MATCH (p:Property) WHERE p.title = 'ignore rules' RETURN p", source="llm")
    assert exc.value.reason == "inline_literal"


def test_inline_literal_allowed_on_template_path() -> None:
    result = _validate("MATCH (p:Property)-[:NEAR]->(u:University {acronym:'UFPB'}) RETURN p")
    assert "UFPB" in result


def test_variable_length_depth_is_capped() -> None:
    result = _validate(
        "MATCH (p:Property)-[:PART_OF|HAS_AMENITY*1..9]->(a:Amenity) RETURN a"
    )
    assert "*1..3" in result
    assert "*1..9" not in result


def test_valid_read_query_passes() -> None:
    cypher = (
        "MATCH (p:Property)-[n:NEAR]->(u:University {acronym:$poi}) "
        "WHERE p.price_rent <= $budget RETURN p, n.distance_m AS distance_m"
    )
    result = _validate(cypher)
    assert result.startswith("MATCH (p:Property)")
    assert result.endswith("LIMIT 25")

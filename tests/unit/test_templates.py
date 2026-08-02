"""Template tests (Doc 06 §3.1): every template validates and slot-matching works."""

from __future__ import annotations

from app.graph.templates import TEMPLATES, template_for
from app.graph.validator import validate
from app.repositories.ports import GraphSchema

_SCHEMA = GraphSchema(
    labels=[
        "Property", "Neighborhood", "City", "Condominium", "Builder", "School",
        "Hospital", "ShoppingMall", "Park", "Beach", "University", "BusLine",
        "FinancingProgram", "Bank", "Amenity", "UserProfile",
    ],
    relationship_types=[
        "LOCATED_IN", "BELONGS_TO", "PART_OF", "BUILT_BY", "HAS_AMENITY", "NEAR",
        "SERVED_BY", "ACCEPTS", "OFFERED_BY", "PREFERS_NEIGHBORHOOD", "WORKS_IN",
        "INTERESTED_IN",
    ],
    property_keys=[
        "id", "transaction", "price_sale", "price_rent", "pets_allowed", "name",
        "security_index", "infrastructure_index", "avg_price_m2_sale",
        "appreciation_rate_yoy", "acronym", "distance_m", "budget_max",
        "transaction_goal", "has_pet",
    ],
)


def test_all_registered_templates_pass_validation() -> None:
    for name, template in TEMPLATES.items():
        result = validate(template.cypher, _SCHEMA, row_limit=25, source="template")
        assert "LIMIT" in result, name


def test_seven_demo_intents_have_a_template() -> None:
    for name in (
        "search_near_poi", "family_recommendation", "financing_eligibility",
        "investment_analysis", "commute_recommendation", "profile_recommendation",
        "pet_friendly_search",
    ):
        assert template_for(name) is not None  # type: ignore[arg-type]


def test_no_template_for_llm_only_intents() -> None:
    assert template_for("legal_question") is None
    assert template_for("general_search") is None


def test_matches_requires_all_declared_slots() -> None:
    tpl = TEMPLATES["search_near_poi"]
    assert tpl.matches({"poi_name": "UFPB", "budget": 2000})
    assert not tpl.matches({"poi_name": "UFPB"})
    assert not tpl.matches({"poi_name": "UFPB", "budget": None})


def test_paramless_template_always_matches() -> None:
    assert TEMPLATES["family_recommendation"].matches({})


def test_build_params_extracts_declared_slots_only() -> None:
    tpl = TEMPLATES["investment_analysis"]
    params = tpl.build_params({"neighborhoods": ["Bessa", "Altiplano"], "extra": "ignored"})
    assert params == {"neighborhoods": ["Bessa", "Altiplano"]}

"""Deterministic ranking tests per intent formula (Doc 06 §5)."""

from __future__ import annotations

from app.graph.ranker import rank
from app.models.evidence import Entity


def _entity(key: str, **props: object) -> Entity:
    return Entity(label="Property", key=key, properties=dict(props))


def test_distance_intent_orders_by_ascending_distance() -> None:
    entities = [
        _entity("far", distance_m=900, price_rent=1000),
        _entity("near", distance_m=100, price_rent=2000),
        _entity("mid", distance_m=400, price_rent=1500),
    ]
    ranked = rank("search_near_poi", entities)
    assert [e.key for e in ranked] == ["near", "mid", "far"]
    assert ranked[0].score is not None and ranked[0].score > ranked[1].score  # type: ignore[operator]


def test_distance_ties_broken_by_price() -> None:
    entities = [
        _entity("pricey", distance_m=300, price_rent=3000),
        _entity("cheap", distance_m=300, price_rent=1200),
    ]
    ranked = rank("pet_friendly_search", entities)
    assert [e.key for e in ranked] == ["cheap", "pricey"]


def test_family_score_favors_security_and_proximity() -> None:
    safe = _entity("safe", security_index=9.0, school_proximity=1.0, park_bonus=1.0)
    unsafe = _entity("unsafe", security_index=3.0, school_proximity=0.0, park_bonus=0.0)
    ranked = rank("family_recommendation", [unsafe, safe])
    assert ranked[0].key == "safe"


def test_investment_score_favors_appreciation_and_infra() -> None:
    strong = _entity("strong", appreciation_rate_yoy=12.0, infrastructure_index=9.0)
    weak = _entity("weak", appreciation_rate_yoy=2.0, infrastructure_index=4.0)
    ranked = rank("investment_analysis", [weak, strong])
    assert ranked[0].key == "strong"


def test_profile_score_mixes_budget_preference_bus() -> None:
    best = _entity("best", budget_slack=0.8, weight=0.9, shared_bus_lines=3)
    worst = _entity("worst", budget_slack=0.1, weight=0.1, shared_bus_lines=0)
    ranked = rank("profile_recommendation", [worst, best])
    assert ranked[0].key == "best"


def test_top_n_truncates() -> None:
    entities = [_entity(f"n{i}", distance_m=i * 10) for i in range(10)]
    assert len(rank("search_near_poi", entities, top_n=3)) == 3


def test_unranked_intent_preserves_order() -> None:
    entities = [_entity("a"), _entity("b"), _entity("c")]
    assert [e.key for e in rank("general_search", entities)] == ["a", "b", "c"]

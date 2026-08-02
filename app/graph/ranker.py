"""Intent-specific ranking of graph entities (Doc 06 §5).

Attaches a ``score`` to each result entity and keeps the top ``top_n`` so the
generation step can order the recommendation. Distance-driven intents sort by
ascending ``distance_m`` (tie-break price); the others by a domain-rule score.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from typing import Any

from app.models.evidence import Entity
from app.models.intent import IntentName

DEFAULT_TOP_N = 5

# Named weights/scales (no magic numbers — Coding Standard §4.4).
_INDEX_SCALE = 10.0  # neighborhood indices are 0..10
_MAX_APPRECIATION_PCT = 15.0  # appreciation normalization ceiling
_MAX_SHARED_BUS_LINES = 3.0

_FAMILY_W = (0.5, 0.3, 0.2)  # security, school proximity, park bonus
_INVESTMENT_W = (0.6, 0.4, 0.1)  # appreciation, infrastructure, builder bonus
_PROFILE_W = (0.4, 0.4, 0.2)  # budget slack, preference weight, shared bus lines

_DISTANCE_INTENTS = frozenset(
    {"search_near_poi", "pet_friendly_search", "commute_recommendation"}
)


def rank(
    intent_name: IntentName, entities: Sequence[Entity], *, top_n: int = DEFAULT_TOP_N
) -> list[Entity]:
    """Return the top ``top_n`` entities, best first, each with a ``score`` set."""
    if intent_name in _DISTANCE_INTENTS:
        ordered = sorted(entities, key=_distance_key)
        scored = [e.model_copy(update={"score": _proximity_score(e)}) for e in ordered]
        return scored[:top_n]

    scorer = _SCORERS.get(intent_name, _relevance_score)
    scored = [e.model_copy(update={"score": scorer(e)}) for e in entities]
    scored.sort(key=lambda e: e.score or 0.0, reverse=True)
    return scored[:top_n]


def _distance_key(entity: Entity) -> tuple[float, float]:
    return _num(entity, "distance_m", math.inf), _price(entity)


def _proximity_score(entity: Entity) -> float:
    return 1.0 / (1.0 + _num(entity, "distance_m", math.inf))


def _family_score(entity: Entity) -> float:
    w_sec, w_school, w_park = _FAMILY_W
    security = _num(entity, "security_index", 0.0) / _INDEX_SCALE
    return (
        w_sec * security
        + w_school * _num(entity, "school_proximity", 0.0)
        + w_park * _num(entity, "park_bonus", 0.0)
    )


def _investment_score(entity: Entity) -> float:
    w_appr, w_infra, w_builder = _INVESTMENT_W
    raw_appreciation = max(_num(entity, "appreciation_rate_yoy", 0.0), 0.0)
    appreciation = min(raw_appreciation / _MAX_APPRECIATION_PCT, 1.0)
    infrastructure = _num(entity, "infrastructure_index", 0.0) / _INDEX_SCALE
    builder = _num(entity, "reputation_score", 0.0) / _INDEX_SCALE
    return w_appr * appreciation + w_infra * infrastructure + w_builder * builder


def _profile_score(entity: Entity) -> float:
    w_budget, w_pref, w_bus = _PROFILE_W
    budget_slack = min(max(_num(entity, "budget_slack", 0.0), 0.0), 1.0)
    preference = min(max(_num(entity, "weight", 0.0), 0.0), 1.0)
    shared_bus = min(_num(entity, "shared_bus_lines", 0.0) / _MAX_SHARED_BUS_LINES, 1.0)
    return w_budget * budget_slack + w_pref * preference + w_bus * shared_bus


def _relevance_score(entity: Entity) -> float:
    return 0.0  # neutral: preserves the query's own ORDER BY for unranked intents


_SCORERS: dict[IntentName, Callable[[Entity], float]] = {
    "family_recommendation": _family_score,
    "investment_analysis": _investment_score,
    "profile_recommendation": _profile_score,
}


def _num(entity: Entity, key: str, default: float) -> float:
    value: Any = entity.properties.get(key)
    if isinstance(value, bool) or not isinstance(value, int | float):
        return default
    return float(value)


def _price(entity: Entity) -> float:
    for key in ("price_rent", "price_sale"):
        value = entity.properties.get(key)
        if isinstance(value, int | float) and not isinstance(value, bool):
            return float(value)
    return math.inf

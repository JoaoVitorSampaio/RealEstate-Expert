"""Per-intent Cypher templates (Doc 03 §7, Doc 06 §3.1).

One parameterized template per intent that the graph path covers. Slot values
reach the query **only** through ``$params`` (never string interpolation);
code-defined enum literals (e.g. ``'rent'``) are the only literals present.
Intents without a template (``legal_question``, ``general_search``) fall through
to the LLM generator (Doc 06 §3.2).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.models.intent import IntentName


@dataclass(frozen=True)
class CypherTemplate:
    """A parameterized read query plus the slot names it binds as ``$params``."""

    cypher: str
    params: tuple[str, ...] = ()

    def matches(self, slots: dict[str, Any]) -> bool:
        """True when every required slot is present and non-empty."""
        return all(slots.get(name) not in (None, "", [], {}) for name in self.params)

    def build_params(self, slots: dict[str, Any]) -> dict[str, Any]:
        """Extract the ``$params`` this template binds from the intent slots."""
        return {name: slots[name] for name in self.params}


_SEARCH_NEAR_POI = CypherTemplate(
    cypher=(
        "MATCH (p:Property)-[n:NEAR]->(u:University {acronym: $poi_name}) "
        "WHERE p.transaction IN ['rent', 'both'] AND p.price_rent <= $budget "
        "OPTIONAL MATCH (p)-[:LOCATED_IN]->(b:Neighborhood) "
        "RETURN p, n.distance_m AS distance_m, b "
        "ORDER BY p.price_rent ASC LIMIT 10"
    ),
    params=("poi_name", "budget"),
)

_FAMILY = CypherTemplate(
    cypher=(
        "MATCH (p:Property)-[:LOCATED_IN]->(b:Neighborhood) WHERE b.security_index >= 7 "
        "MATCH (p)-[:NEAR]->(s:School) "
        "MATCH (p)-[:NEAR]->(h:Hospital) "
        "OPTIONAL MATCH (p)-[:NEAR]->(pk:Park) "
        "RETURN p, b, collect(DISTINCT s) AS schools, collect(DISTINCT h) AS hospitals, "
        "collect(DISTINCT pk) AS parks "
        "ORDER BY b.security_index DESC LIMIT 10"
    ),
)

_INVESTMENT = CypherTemplate(
    cypher=(
        "MATCH (b:Neighborhood) WHERE b.name IN $neighborhoods "
        "OPTIONAL MATCH (p:Property)-[:LOCATED_IN]->(b) "
        "RETURN b.name AS name, b.appreciation_rate_yoy AS appreciation_rate_yoy, "
        "b.avg_price_m2_sale AS avg_price_m2_sale, b.infrastructure_index AS infrastructure_index, "
        "b.security_index AS security_index, count(p) AS listings "
        "ORDER BY b.appreciation_rate_yoy DESC LIMIT 10"
    ),
    params=("neighborhoods",),
)

_FINANCING = CypherTemplate(
    cypher=(
        "MATCH (p:Property)-[:ACCEPTS]->(f:FinancingProgram {name: $program}) "
        "RETURN p, f LIMIT 10"
    ),
    params=("program",),
)

_PET_FRIENDLY = CypherTemplate(
    cypher=(
        "MATCH (p:Property {pets_allowed: true})-[n:NEAR]->(pk:Park) "
        "RETURN p, pk, n.distance_m AS distance_m ORDER BY n.distance_m ASC LIMIT 10"
    ),
)

_COMMUTE = CypherTemplate(
    cypher=(
        "MATCH (p:Property)-[:LOCATED_IN]->(b:Neighborhood {name: $work_neighborhood}) "
        "RETURN p, b ORDER BY b.security_index DESC LIMIT 10"
    ),
    params=("work_neighborhood",),
)

_PROFILE = CypherTemplate(
    cypher=(
        "MATCH (u:UserProfile {id: $profile_id}) "
        "OPTIONAL MATCH (u)-[:WORKS_IN]->(w:Neighborhood) "
        "MATCH (p:Property)-[:LOCATED_IN]->(b:Neighborhood) "
        "WHERE ((u.transaction_goal = 'rent' AND p.price_rent <= u.budget_max) "
        "OR (u.transaction_goal IN ['buy', 'invest'] AND p.price_sale <= u.budget_max)) "
        "AND (u.has_pet = false OR p.pets_allowed = true) "
        "OPTIONAL MATCH (b)-[:SERVED_BY]->(bus:BusLine)<-[:SERVED_BY]-(w) "
        "RETURN p, b, w, collect(DISTINCT bus) AS shared_bus_lines "
        "ORDER BY b.security_index DESC LIMIT 10"
    ),
    params=("profile_id",),
)

_NEIGHBORHOOD_INFO = CypherTemplate(
    cypher="MATCH (b:Neighborhood) RETURN b ORDER BY b.infrastructure_index DESC LIMIT 10",
)

TEMPLATES: dict[IntentName, CypherTemplate] = {
    "search_near_poi": _SEARCH_NEAR_POI,
    "family_recommendation": _FAMILY,
    "investment_analysis": _INVESTMENT,
    "financing_eligibility": _FINANCING,
    "pet_friendly_search": _PET_FRIENDLY,
    "commute_recommendation": _COMMUTE,
    "profile_recommendation": _PROFILE,
    "neighborhood_info": _NEIGHBORHOOD_INFO,
}


def template_for(intent_name: IntentName) -> CypherTemplate | None:
    """Return the template for ``intent_name``, or ``None`` when the LLM path applies."""
    return TEMPLATES.get(intent_name)

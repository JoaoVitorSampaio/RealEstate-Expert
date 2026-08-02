"""Intent parsing/normalization tests (Doc 06 §2.1)."""

from __future__ import annotations

from app.agents.intent import IntentDetector
from tests.fakes import FakeLLMClient


def _detector(*responses: str) -> IntentDetector:
    return IntentDetector(FakeLLMClient(responses=list(responses)))


def test_classifies_valid_json() -> None:
    detector = _detector(
        '{"name": "search_near_poi", "slots": {"poi_name": "UFPB", "budget": 2000}}'
    )
    intent = detector.detect("perto da UFPB até 2000")
    assert intent.name == "search_near_poi"
    assert intent.slots["budget"] == 2000


def test_strips_code_fences_and_prose() -> None:
    detector = _detector('Claro:\n```json\n{"name": "pet_friendly_search", "slots": {}}\n```')
    assert detector.detect("pets perto de parques").name == "pet_friendly_search"


def test_money_string_is_normalized_to_int() -> None:
    detector = _detector('{"name": "family_recommendation", "slots": {"budget": "450 mil"}}')
    assert detector.detect("filhos, até 450 mil").slots["budget"] == 450000


def test_neighborhood_alias_is_resolved() -> None:
    detector = _detector(
        '{"name": "commute_recommendation", "slots": {"work_neighborhood": "cidade universitária"}}'
    )
    intent = detector.detect("trabalho na cidade universitária")
    assert intent.slots["work_neighborhood"] == "Bancários"


def test_parse_failure_then_retry_succeeds() -> None:
    detector = _detector(
        "desculpe, não sei", '{"name": "neighborhood_info", "slots": {"criteria": "x"}}'
    )
    assert detector.detect("qual bairro?").name == "neighborhood_info"


def test_two_failures_fall_back_to_general_search() -> None:
    detector = _detector("lixo", "mais lixo")
    intent = detector.detect("???")
    assert intent.name == "general_search"
    assert intent.slots == {}


def test_invalid_intent_name_falls_back() -> None:
    detector = _detector('{"name": "nonsense", "slots": {}}', '{"name": "nonsense", "slots": {}}')
    assert detector.detect("x").name == "general_search"

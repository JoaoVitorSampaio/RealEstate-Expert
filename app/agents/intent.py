"""Intent detection node (Doc 06 §2.1).

Single few-shot LLM call (``app/prompts/intent.md``) parsed into the ``Intent``
model; on parse failure one retry, then a ``general_search`` fallback. Slots are
normalized after parsing: money strings → int BRL, neighborhood aliases → canon.
"""

from __future__ import annotations

import json
import re
from typing import Any, get_args

from app.models.intent import Intent, IntentName
from app.repositories.ports import LLMClient
from app.utils.prompts import load_prompt

_VALID_NAMES = frozenset(get_args(IntentName))

# Slots that hold a monetary amount (Doc 06 §2.1 normalization).
_MONEY_SLOTS = frozenset({"budget", "budget_max", "max_income"})
# Slots that hold neighborhood name(s), subject to the alias table.
_NEIGHBORHOOD_SLOTS = frozenset({"neighborhood", "work_neighborhood", "neighborhoods"})
# Neighborhood aliases (Doc 06 §2.1 example) — lowercased keys.
_NEIGHBORHOOD_ALIASES = {
    "cidade universitaria": "Bancários",
    "cidade universitária": "Bancários",
}

_MONEY_RE = re.compile(r"[^0-9,.]")


class IntentDetector:
    """Classify a question into an ``Intent`` via the intent prompt + an LLM."""

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm
        self._prompt = load_prompt("intent.md")

    def detect(self, question: str) -> Intent:
        intent = self._parse(self._call(question))
        if intent is None:
            intent = self._parse(self._call(question))  # single corrective retry
        if intent is None:
            return Intent(name="general_search", slots={})
        return _normalize(intent)

    def _call(self, question: str) -> str:
        prompt = f'{self._prompt}\n\nPergunta: "{question}"'
        return self._llm.complete(prompt, temperature=0.0)

    @staticmethod
    def _parse(raw: str) -> Intent | None:
        try:
            start, end = raw.index("{"), raw.rindex("}") + 1
            data = json.loads(raw[start:end])
        except (ValueError, json.JSONDecodeError):
            return None
        if not isinstance(data, dict) or data.get("name") not in _VALID_NAMES:
            return None
        slots = data.get("slots")
        return Intent(name=data["name"], slots=slots if isinstance(slots, dict) else {})


def _normalize(intent: Intent) -> Intent:
    slots: dict[str, Any] = dict(intent.slots)
    for key in _MONEY_SLOTS & slots.keys():
        amount = _parse_money(slots[key])
        if amount is not None:
            slots[key] = amount
    for key in _NEIGHBORHOOD_SLOTS & slots.keys():
        slots[key] = _resolve_alias(slots[key])
    return Intent(name=intent.name, slots=slots)


def _parse_money(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if not isinstance(value, str):
        return None
    text = value.strip().lower().replace("r$", "").replace(" ", "")
    multiplier = 1
    if text.endswith("mil"):
        multiplier, text = 1000, text[:-3]
    elif text.endswith("k"):
        multiplier, text = 1000, text[:-1]
    text = _MONEY_RE.sub("", text).replace(".", "").replace(",", ".")
    try:
        return int(float(text) * multiplier)
    except ValueError:
        return None


def _resolve_alias(value: Any) -> Any:
    if isinstance(value, str):
        return _NEIGHBORHOOD_ALIASES.get(value.strip().lower(), value)
    if isinstance(value, list):
        return [_resolve_alias(item) for item in value]
    return value

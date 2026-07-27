"""Unit tests for :mod:`app.utils.logging`."""

from __future__ import annotations

import json

import pytest

from app.utils.logging import (
    bind_correlation_id,
    clear_correlation_id,
    configure_logging,
    get_correlation_id,
    get_logger,
)


def _last_json_line(captured: str) -> dict[str, object]:
    lines = [line for line in captured.strip().splitlines() if line.strip()]
    return json.loads(lines[-1])


def test_emits_parseable_json_with_level_and_fields(
    capsys: pytest.CaptureFixture[str],
) -> None:
    clear_correlation_id()
    configure_logging("INFO")
    get_logger("test").info("hello", foo="bar")

    payload = _last_json_line(capsys.readouterr().out)
    assert payload["event"] == "hello"
    assert payload["foo"] == "bar"
    assert payload["level"] == "info"
    assert "timestamp" in payload


def test_correlation_id_propagates_when_bound(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging("INFO")
    bind_correlation_id("corr-42")
    assert get_correlation_id() == "corr-42"

    get_logger("test").info("with-id")

    payload = _last_json_line(capsys.readouterr().out)
    assert payload["correlation_id"] == "corr-42"


def test_correlation_id_absent_when_not_bound(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging("INFO")
    clear_correlation_id()

    get_logger("test").info("no-id")

    payload = _last_json_line(capsys.readouterr().out)
    assert "correlation_id" not in payload

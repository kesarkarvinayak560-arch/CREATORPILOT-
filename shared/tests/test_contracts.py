"""Contract tests: fixtures validate, schemas match the models, events round-trip."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from shared.contracts import pydantic as contracts
from shared.contracts.enums import JobKind, JobState, SignalLevel, signal_level
from shared.contracts.events import JobFinished, JobQueued, parse_event
from shared.contracts.json_schema.generate import schemas

ROOT = Path(__file__).resolve().parents[1] / "contracts"
FIXTURES = sorted((ROOT / "fixtures").glob("*.json"))


@pytest.mark.parametrize("path", FIXTURES, ids=lambda p: p.stem)
def test_fixture_validates(path: Path) -> None:
    model = getattr(contracts, path.stem)
    model.model_validate(json.loads(path.read_text(encoding="utf-8")))


def test_committed_schemas_match_models() -> None:
    for name, schema in schemas().items():
        committed = ROOT / "json_schema" / f"{name}.json"
        assert committed.is_file(), f"run python -m shared.contracts.json_schema.generate ({name})"
        assert json.loads(committed.read_text(encoding="utf-8")) == schema, f"{name} schema drifted"


def test_extra_fields_rejected() -> None:
    with pytest.raises(ValidationError):
        contracts.Video(id="v", creator_id="u", unknown_field=1)


def test_signal_levels() -> None:
    assert signal_level(0.9) is SignalLevel.HIGH
    assert signal_level(0.5) is SignalLevel.MEDIUM
    assert signal_level(0.1) is SignalLevel.LOW


def test_event_roundtrip() -> None:
    event = JobQueued(job_id="j1", kind=JobKind.REPURPOSING, user_id="u1")
    back = parse_event(json.loads(json.dumps(event.envelope())))
    assert back == event
    assert parse_event(JobFinished(job_id="j1", state=JobState.FAILED).envelope()).state == "failed"

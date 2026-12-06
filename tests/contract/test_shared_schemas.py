"""The committed JSON schemas are exactly what the Pydantic contracts generate,
and every fixture validates against its contract. A failing test here means a
contract changed without regenerating ``shared/contracts/json_schema``."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from shared.contracts import pydantic as contracts
from shared.contracts.json_schema.generate import schemas

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / "shared" / "contracts" / "json_schema"
FIXTURE_DIR = ROOT / "shared" / "contracts" / "fixtures"


@pytest.mark.parametrize("name", sorted(schemas()))
def test_committed_schema_is_current(name: str) -> None:
    committed = json.loads((SCHEMA_DIR / f"{name}.json").read_text(encoding="utf-8"))
    assert committed == schemas()[name], (
        f"run: python -m shared.contracts.json_schema.generate ({name})"
    )


@pytest.mark.parametrize("path", sorted(FIXTURE_DIR.glob("*.json")), ids=lambda p: p.stem)
def test_fixture_validates(path: Path) -> None:
    model = getattr(contracts, path.stem)
    model.model_validate_json(path.read_text(encoding="utf-8"))

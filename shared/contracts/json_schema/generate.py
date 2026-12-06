"""Write one JSON Schema file per contract model into this folder.

Run from the repository root:  python -m shared.contracts.json_schema.generate
``shared/tests`` fails if the committed schemas drift from the models.
"""

from __future__ import annotations

import json
from pathlib import Path

from shared.contracts.pydantic import ALL_MODELS

HERE = Path(__file__).resolve().parent


def schemas() -> dict[str, dict]:
    return {m.__name__: m.model_json_schema() for m in ALL_MODELS}


def main() -> None:
    for name, schema in schemas().items():
        (HERE / f"{name}.json").write_text(
            json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    print(f"wrote {len(ALL_MODELS)} schemas to {HERE}")


if __name__ == "__main__":
    main()

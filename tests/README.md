# Cross-module tests

Unit tests live next to their code (`backend/tests`, `shared/tests`,
`intelligence/*/tests`, ...). This folder holds tests that span modules:

| Folder | What | Run |
|---|---|---|
| `contract/` | Shared JSON schemas match the Pydantic contracts; fixtures validate | `pytest tests/contract` |
| `integration/` | Full API flows in-process (SQLite, offline LLM) | `pytest tests/integration` |
| `end_to_end/` | Smoke test against a running stack over HTTP | `python tests/end_to_end/smoke.py --base http://localhost:8000` |
| `fixtures/` | Sample script, comments and competitor data used above | - |

Run this folder on its own (`pytest tests`): it is a package named `tests`,
like `backend/tests`, so the two are collected in separate runs.

# Demo

Material for showing CreatorPilot end to end.

- `../docs/demo_script.md`: the 8-minute walkthrough.
- `sample_requests.http`: the main API calls, runnable from VS Code (REST Client) or JetBrains.
- Inputs: `../tests/fixtures/sample_script.txt`, `sample_comments.json`, `sample_competitors.json`.

Run with sample data only (no backend): set `NEXT_PUBLIC_USE_MOCKS=true` in
`frontend/.env.local` and start the frontend.

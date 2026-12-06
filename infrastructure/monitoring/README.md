# Monitoring

- `prometheus.yml`: scrapes the API health endpoint and the Redis / Postgres exporters.
- `alerts.yml`: API down, Redis memory, Postgres connections.

The API logs one JSON-friendly line per request with a request ID
(`app.core.logging`), so logs can be shipped to any collector as-is.
YouTube quota use is visible at `GET /api/v1/analytics/quota`.

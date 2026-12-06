# Infrastructure

Owner: Member 3. Everything needed to run CreatorPilot outside a laptop.

| Path | What it is |
|---|---|
| `docker/backend.Dockerfile` | FastAPI API (uvicorn). |
| `docker/worker.Dockerfile` | Celery worker + beat for analysis, outcome tracking, topic refresh and publishing. |
| `docker/render.Dockerfile` | Celery worker on the `render` queue (`render.clips`): selects moments and renders 9:16 MP4s with burned-in captions via `clip_renderer`. |
| `docker/frontend.Dockerfile` | Next.js standalone server. |
| `postgres/init/` | SQL run once when the Postgres volume is created (extensions, roles). |
| `redis/redis.conf` | Cache + broker config (AOF on, memory cap, LRU on cache keys only). |
| `mlflow/` | Optional MLflow tracking server for M2 training runs. |
| `monitoring/` | Prometheus scrape config and alert rules. |
| `deployment/staging`, `deployment/production` | Compose overlays and env templates per environment. |

Local development still uses the root `docker-compose.yml`. Staging and
production layer an overlay on top of it:

```sh
docker compose -f docker-compose.yml -f infrastructure/deployment/staging/compose.yml up -d --build
```

Secrets are never committed: each environment reads an `.env` that lives only
on the host (see `deployment/*/env.example`).

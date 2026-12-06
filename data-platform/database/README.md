# Database

PostgreSQL 16 is the system of record. The schema is owned by the backend:

- Models: `backend/app/db/models/` (one module per table group)
- Migrations: `backend/app/db/migrations/versions/` (Alembic)
- Local init scripts: `infrastructure/postgres/init/`

## Run migrations

```bash
cd backend && alembic upgrade head
```

In development, if Postgres is unreachable, the API falls back to SQLite at
`var/data/creatorpilot.db` (see `DB_FALLBACK_TO_SQLITE`). Never rely on the
fallback in staging or production.

## Conventions

- Primary keys are opaque strings (`generate_id(prefix)`), never sequential.
- Every user-owned row has `user_id` with `ON DELETE CASCADE`, so account
  erasure (`privacy_service`) removes all creator data in one delete.
- External data keeps provenance in `data_source_records` (source, URL,
  license, fetched_at, expires_at). Expired rows are purged by a worker task.
- Predictions are stored with their feature snapshot so they can be scored
  against `performance_observations` later (live accuracy, retraining).

## Backups

Nightly `pg_dump` to object storage, 14 daily and 8 weekly copies. Restore
drills monthly on staging (see `docs/deployment.md`).

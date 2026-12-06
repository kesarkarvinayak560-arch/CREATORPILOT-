-- Runs once, when the Postgres data volume is first created.
-- Tables themselves are created by Alembic migrations (backend/alembic), not here.

CREATE EXTENSION IF NOT EXISTS pgcrypto;   -- gen_random_uuid() for ad-hoc scripts
CREATE EXTENSION IF NOT EXISTS pg_trgm;    -- fuzzy title / topic search
CREATE EXTENSION IF NOT EXISTS citext;     -- case-insensitive emails

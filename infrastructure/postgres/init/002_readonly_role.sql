-- Read-only role for analytics notebooks and dashboards. Set its password
-- after creation: ALTER ROLE creatorpilot_readonly PASSWORD '...';
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'creatorpilot_readonly') THEN
        CREATE ROLE creatorpilot_readonly NOLOGIN;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE creatorpilot TO creatorpilot_readonly;
GRANT USAGE ON SCHEMA public TO creatorpilot_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO creatorpilot_readonly;

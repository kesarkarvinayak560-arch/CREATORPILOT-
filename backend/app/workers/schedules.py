"""Periodic jobs (Celery beat). Intervals are in seconds."""

from __future__ import annotations

HOUR = 3600

BEAT_SCHEDULE: dict[str, dict[str, object]] = {
    "topics-refresh-daily": {"task": "topics.refresh_all", "schedule": 24 * HOUR},
    "analytics-sync": {"task": "analytics.sync_all", "schedule": 6 * HOUR},
    "outcomes-track": {"task": "outcomes.track_recent", "schedule": HOUR},
    "publish-due": {"task": "publish.run_due", "schedule": 60},
    "data-purge-expired": {"task": "topics.purge_expired", "schedule": 24 * HOUR},
}

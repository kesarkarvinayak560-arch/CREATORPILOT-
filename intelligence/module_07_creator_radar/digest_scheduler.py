"""When to send the daily / weekly / monthly niche digest, and what goes in it."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

SECTIONS = {
    "daily": ["breaking_news", "rising_searches", "ideas_today"],
    "weekly": ["trend_direction", "top_videos", "upcoming_events", "content_calendar"],
    "monthly": ["rpm_range", "niche_growth", "working_formats", "seasonal_patterns"],
}


def next_send(
    kind: str,
    *,
    send_at: str = "07:00",
    utc_offset_minutes: int = 0,
    weekday: int = 0,
    now: datetime | None = None,
) -> datetime:
    """Next send time in UTC. Weekly goes out on ``weekday`` (0 = Monday); monthly on the 1st."""
    if kind not in SECTIONS:
        raise ValueError(f"unknown digest kind {kind!r}")
    tz = timezone(timedelta(minutes=utc_offset_minutes))
    local_now = (now or datetime.now(UTC)).astimezone(tz)
    hh, mm = (int(x) for x in send_at.split(":"))
    candidate = local_now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if kind == "daily":
        if candidate <= local_now:
            candidate += timedelta(days=1)
    elif kind == "weekly":
        candidate += timedelta(days=(weekday - candidate.weekday()) % 7)
        if candidate <= local_now:
            candidate += timedelta(days=7)
    else:
        candidate = candidate.replace(day=1)
        if candidate <= local_now:
            month = candidate.month % 12 + 1
            year = candidate.year + (1 if month == 1 else 0)
            candidate = candidate.replace(year=year, month=month)
    return candidate.astimezone(UTC)


def due(kind: str, last_sent: datetime | None, *, now: datetime | None = None) -> bool:
    now = now or datetime.now(UTC)
    if last_sent is None:
        return True
    return next_send(kind, now=last_sent) <= now

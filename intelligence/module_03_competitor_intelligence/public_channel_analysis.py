"""Summarise a public channel from its recent videos (YouTube Data API fields)."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any


def parse_ts(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        ts = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return ts if ts.tzinfo else ts.replace(tzinfo=UTC)


def median(values: Sequence[float]) -> float:
    vals = sorted(values)
    if not vals:
        return 0.0
    mid = len(vals) // 2
    return float(vals[mid]) if len(vals) % 2 else (vals[mid - 1] + vals[mid]) / 2


def analyse_channel(
    channel: dict[str, Any], videos: Sequence[dict[str, Any]], *, now: datetime | None = None
) -> dict[str, Any]:
    now = now or datetime.now(UTC)
    dates = sorted(d for d in (parse_ts(v.get("published_at")) for v in videos) if d)
    span_weeks = max(1.0, (now - dates[0]).days / 7) if dates else 1.0
    views = [float(v.get("views") or 0) for v in videos]
    subs = int(channel.get("subscribers") or 0)
    med = median(views)
    return {
        "channel_id": channel.get("channel_id") or channel.get("id"),
        "name": channel.get("name", ""),
        "subscribers": subs,
        "video_count": len(videos),
        "median_views": med,
        "uploads_per_week": round(len(dates) / span_weeks, 2) if dates else 0.0,
        "median_duration_s": median([float(v.get("duration_seconds") or 0) for v in videos]),
        "views_per_subscriber": round(med / subs, 3) if subs else None,
        "last_upload_days": (now - dates[-1]).days if dates else None,
    }

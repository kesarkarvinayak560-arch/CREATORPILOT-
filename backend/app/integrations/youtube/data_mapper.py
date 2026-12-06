"""Map raw YouTube API payloads onto platform records.

Keeps API field names in one place: services work with plain dicts shaped like
``Video`` and ``PerformanceObservation`` rows, never with raw API JSON.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from app.integrations.youtube.client import parse_iso_duration


def _int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _when(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def map_video_item(item: dict[str, Any]) -> dict[str, Any]:
    """Map a ``videos.list`` item (snippet, contentDetails, statistics) to a video row."""
    snippet = item.get("snippet", {})
    details = item.get("contentDetails", {})
    stats = item.get("statistics", {})
    return {
        "external_video_id": item.get("id"),
        "title": snippet.get("title", ""),
        "description": snippet.get("description"),
        "published_at": _when(snippet.get("publishedAt")),
        "language": snippet.get("defaultAudioLanguage") or snippet.get("defaultLanguage"),
        "duration_seconds": float(parse_iso_duration(details.get("duration", "PT0S"))),
        "tags": list(snippet.get("tags", [])),
        "views": _int(stats.get("viewCount")),
        "likes": _int(stats.get("likeCount")),
        "comments": _int(stats.get("commentCount")),
    }


def map_comment_thread(item: dict[str, Any]) -> dict[str, Any]:
    """Map a ``commentThreads.list`` item to the comment shape module 02 consumes."""
    snippet = item.get("snippet", {})
    top = snippet.get("topLevelComment", {}).get("snippet", {})
    return {
        "id": item.get("id"),
        "text": top.get("textOriginal") or top.get("textDisplay", ""),
        "likes": _int(top.get("likeCount")) or 0,
        "replies": _int(snippet.get("totalReplyCount")) or 0,
        "published_at": top.get("publishedAt"),
    }


def map_analytics_report(report: dict[str, Any]) -> list[dict[str, Any]]:
    """Turn a YouTube Analytics ``reports.query`` response into a list of row dicts."""
    headers = [h["name"] for h in report.get("columnHeaders", [])]
    return [dict(zip(headers, row, strict=False)) for row in report.get("rows") or []]


def map_performance(
    video_id: str, row: dict[str, Any], published_at: datetime | None
) -> dict[str, Any]:
    """Build a ``PerformanceObservation`` dict from one Analytics row."""
    now = datetime.now(UTC)
    hours = None
    if published_at is not None:
        hours = int((now - published_at).total_seconds() // 3600)
    return {
        "video_id": video_id,
        "observed_at": now,
        "hours_since_publish": hours,
        "views": _int(row.get("views")),
        "avg_view_percentage": row.get("averageViewPercentage"),
        "avg_view_duration_s": row.get("averageViewDuration"),
        "likes": _int(row.get("likes")),
        "comments": _int(row.get("comments")),
        "source": "youtube_analytics",
    }


def map_retention_curve(rows: list[dict[str, Any]]) -> list[list[float]]:
    """Map ``elapsedVideoTimeRatio`` / ``audienceWatchRatio`` rows to ``[[x, y], ...]``."""
    curve = [
        [float(r["elapsedVideoTimeRatio"]), float(r["audienceWatchRatio"])]
        for r in rows
        if "elapsedVideoTimeRatio" in r and "audienceWatchRatio" in r
    ]
    return sorted(curve)

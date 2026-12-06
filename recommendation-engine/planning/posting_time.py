"""Best time to post: from the creator's own history when there is enough, else defaults."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta, timezone
from typing import Any

DEFAULT_SLOTS = {
    "IN": ("Fri", 18),
    "US": ("Thu", 15),
    "GB": ("Sat", 11),
}
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
MIN_VIDEOS = 8


def best_posting_time(
    videos: Sequence[dict[str, Any]], *, region: str = "US", utc_offset_minutes: int = 0
) -> dict[str, Any]:
    """``videos``: ``[{published_at, views}]``. Views are compared within the creator's history."""
    tz = timezone(timedelta(minutes=utc_offset_minutes))
    by_slot: dict[tuple[int, int], list[float]] = defaultdict(list)
    for v in videos:
        raw = v.get("published_at")
        if not raw:
            continue
        ts = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        ts = (ts if ts.tzinfo else ts.replace(tzinfo=UTC)).astimezone(tz)
        by_slot[(ts.weekday(), ts.hour // 3 * 3)].append(float(v.get("views") or 0))
    if sum(len(x) for x in by_slot.values()) >= MIN_VIDEOS:
        overall = sorted(float(v.get("views") or 0) for v in videos)[len(videos) // 2] or 1.0
        (day, hour), vals = max(
            ((k, vals) for k, vals in by_slot.items() if len(vals) >= 2),
            key=lambda kv: sorted(kv[1])[len(kv[1]) // 2],
            default=(None, None),
        ) or (None, None)
        if day is not None and vals:
            lift = sorted(vals)[len(vals) // 2] / overall
            return {
                "day": DAYS[day],
                "hour": hour,
                "label": f"{DAYS[day]} {hour:02d}:00-{hour + 3:02d}:00",
                "basis": "your past uploads",
                "lift": round(lift, 2),
            }
    day, hour = DEFAULT_SLOTS.get(region.upper(), ("Thu", 17))
    return {
        "day": day,
        "hour": hour,
        "label": f"{day} {hour:02d}:00 local",
        "basis": "regional default until you have more uploads",
        "lift": None,
    }

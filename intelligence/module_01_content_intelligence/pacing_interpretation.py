"""Pacing: speaking rate per window and long slow or rushed stretches."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.text_utils import fmt_ts, tokens

SLOW_WPM = 110
FAST_WPM = 200


def words_per_minute(
    segments: Sequence[dict[str, Any]], duration_s: float, window_s: float = 30.0
) -> list[dict[str, Any]]:
    buckets = max(1, int(duration_s // window_s) + 1)
    counts = [0] * buckets
    for seg in segments:
        idx = min(buckets - 1, int(float(seg.get("start_seconds", 0)) // window_s))
        counts[idx] += len(tokens(str(seg.get("text", ""))))
    return [
        {
            "start_s": i * window_s,
            "end_s": min(duration_s, (i + 1) * window_s),
            "wpm": c * 60 / window_s,
        }
        for i, c in enumerate(counts)
    ]


def interpret_pacing(segments: Sequence[dict[str, Any]], duration_s: float) -> dict[str, Any]:
    windows = words_per_minute(segments, duration_s)
    spoken = [w for w in windows if w["wpm"] > 0]
    avg = sum(w["wpm"] for w in spoken) / max(1, len(spoken))
    notes = []
    for w in spoken:
        at = fmt_ts(w["start_s"])
        if w["wpm"] < SLOW_WPM and w["end_s"] - w["start_s"] >= 20:
            notes.append(
                {
                    "at_s": w["start_s"],
                    "kind": "fix",
                    "text": f"Slow stretch at {at} ({w['wpm']:.0f} wpm): "
                    "tighten or add a visual change.",
                }
            )
        elif w["wpm"] > FAST_WPM:
            notes.append(
                {
                    "at_s": w["start_s"],
                    "kind": "fix",
                    "text": f"Rushed at {at} ({w['wpm']:.0f} wpm): give the key point a beat.",
                }
            )
    variety = 0.0
    if len(spoken) > 1:
        mean = avg or 1
        variety = (sum((w["wpm"] - mean) ** 2 for w in spoken) / len(spoken)) ** 0.5 / mean
    return {
        "avg_wpm": round(avg, 1),
        "variety": round(variety, 3),
        "windows": windows,
        "notes": notes[:6],
    }

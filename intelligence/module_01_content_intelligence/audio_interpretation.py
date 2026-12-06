"""Audio: loudness consistency, silences and energy peaks (from RMS windows)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.text_utils import fmt_ts


def interpret_audio(
    rms_windows: Sequence[float],
    *,
    window_s: float,
    silence_ratio: float = 0.0,
    silence_floor: float = 0.02,
) -> dict[str, Any]:
    values = [float(v) for v in rms_windows]
    if not values:
        return {"available": False, "notes": [], "consistency": None, "peaks": []}
    voiced = [v for v in values if v >= silence_floor] or values
    mean = sum(voiced) / len(voiced)
    spread = (sum((v - mean) ** 2 for v in voiced) / len(voiced)) ** 0.5
    consistency = 1.0 - min(1.0, spread / (mean or 1.0))
    notes: list[dict[str, Any]] = []
    run_start = None
    for i, v in enumerate([*values, 1.0]):
        if v < silence_floor and run_start is None:
            run_start = i
        elif v >= silence_floor and run_start is not None:
            length = (i - run_start) * window_s
            if length >= 3:
                at = run_start * window_s
                notes.append(
                    {
                        "at_s": at,
                        "kind": "fix",
                        "text": f"{length:.0f}s of near silence at {fmt_ts(at)}: "
                        "cut it or add music.",
                    }
                )
            run_start = None
    if consistency < 0.5:
        notes.append(
            {"at_s": 0, "kind": "fix", "text": "Volume jumps a lot; normalise the voice track."}
        )
    ranked = sorted(range(len(values)), key=lambda i: -values[i])[:3]
    peaks = [{"at_s": i * window_s, "energy": round(values[i], 4)} for i in sorted(ranked)]
    return {
        "available": True,
        "consistency": round(consistency, 3),
        "silence_ratio": round(silence_ratio, 3),
        "peaks": peaks,
        "notes": notes[:5],
    }

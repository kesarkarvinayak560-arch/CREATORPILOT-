"""Turn raw trend samples into the direction and rising-term signals the UI shows."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

# Google Trends geo codes for the regions creators pick in onboarding.
REGIONS: dict[str, str] = {
    "Global": "",
    "India": "IN",
    "United States": "US",
    "United Kingdom": "GB",
    "Canada": "CA",
    "Australia": "AU",
    "Germany": "DE",
    "Brazil": "BR",
    "Indonesia": "ID",
    "Philippines": "PH",
}


@dataclass(frozen=True)
class TrendDirection:
    label: Literal["rising", "steady", "falling"]
    slope: float  # relative change per period, -1..1


def trend_direction(series: list[float], *, threshold: float = 0.1) -> TrendDirection:
    """Compare the recent half of an interest series with the earlier half."""
    clean = [max(0.0, float(v)) for v in series]
    if len(clean) < 2:
        return TrendDirection("steady", 0.0)
    mid = len(clean) // 2
    early = sum(clean[:mid]) / mid
    late = sum(clean[mid:]) / (len(clean) - mid)
    slope = (late - early) / max(early, late, 1e-9)
    if slope > threshold:
        return TrendDirection("rising", round(slope, 3))
    if slope < -threshold:
        return TrendDirection("falling", round(slope, 3))
    return TrendDirection("steady", round(slope, 3))


def rising_terms(today: list[str], previous: list[str], *, limit: int = 10) -> list[str]:
    """Terms present today that were absent from the previous snapshot."""
    seen = {t.strip().lower() for t in previous}
    out: list[str] = []
    for term in today:
        key = term.strip().lower()
        if key and key not in seen and key not in {o.lower() for o in out}:
            out.append(term.strip())
        if len(out) >= limit:
            break
    return out

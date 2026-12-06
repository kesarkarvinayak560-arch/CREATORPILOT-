"""Google Trends and YouTube autocomplete demand signals.

There is no official search-volume API, so demand is estimated from proxies:
Google Trends daily RSS (rising searches by region) and YouTube search
suggestions. The fetching adapter lives in ``app.integrations.trends``; this
package adds the region table and the scoring helpers module 07 consumes.
"""

from __future__ import annotations

from app.integrations.google_trends.signals import (
    REGIONS,
    TrendDirection,
    rising_terms,
    trend_direction,
)
from app.integrations.trends import TrendSignalData, TrendsIntegration

__all__ = [
    "REGIONS",
    "TrendDirection",
    "TrendSignalData",
    "TrendsIntegration",
    "rising_terms",
    "trend_direction",
]

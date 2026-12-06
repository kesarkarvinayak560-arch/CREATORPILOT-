"""YouTube Data API quota accounting.

Every Data API call has a fixed unit cost (search is 100 units, most reads are
1) and a project gets 10,000 units a day by default. ``QuotaManager`` reserves
units in the shared cache/quota ledger *before* a call, so the platform stops
calling the API instead of getting a 403 halfway through a job.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.core.errors import QuotaExceededError
from app.integrations.cache import CacheAndQuotaStore

PROVIDER = "youtube"

# Unit costs from the YouTube Data API v3 quota table.
COSTS: dict[str, int] = {
    "search.list": 100,
    "videos.list": 1,
    "channels.list": 1,
    "playlistItems.list": 1,
    "commentThreads.list": 1,
    "videos.insert": 1600,
    "thumbnails.set": 50,
    "captions.list": 50,
}


@dataclass(frozen=True)
class QuotaStatus:
    used: int
    limit: int

    @property
    def remaining(self) -> int:
        return max(0, self.limit - self.used)

    @property
    def fraction_used(self) -> float:
        return self.used / self.limit if self.limit else 1.0


class QuotaManager:
    """Reserve and report YouTube API quota against the daily budget."""

    def __init__(self, store: CacheAndQuotaStore, daily_limit: int) -> None:
        self._store = store
        self._limit = daily_limit

    @staticmethod
    def cost(operation: str, calls: int = 1) -> int:
        if operation not in COSTS:
            raise KeyError(f"Unknown YouTube API operation: {operation}")
        return COSTS[operation] * max(1, calls)

    def can_afford(self, operation: str, calls: int = 1) -> bool:
        return self.status().remaining >= self.cost(operation, calls)

    def reserve(self, operation: str, calls: int = 1) -> None:
        """Reserve units for ``operation`` or raise ``QuotaExceededError``."""
        units = self.cost(operation, calls)
        if not self._store.consume_quota(PROVIDER, units, limit=self._limit):
            raise QuotaExceededError(
                "The daily YouTube API budget is used up. Cached data is still shown; "
                "fresh data resumes tomorrow.",
                title="YouTube quota reached",
                code="youtube_quota_exceeded",
            )

    def status(self) -> QuotaStatus:
        return QuotaStatus(used=self._store.get_quota_usage(PROVIDER), limit=self._limit)

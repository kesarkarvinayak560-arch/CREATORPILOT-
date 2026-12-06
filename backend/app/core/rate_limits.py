"""In-process sliding-window rate limiter for API endpoints.

Good for a single API process and for tests. Behind several workers, put the
same limits in the reverse proxy or swap the store for Redis
(``data-platform/cache``); the ``RateLimiter`` interface stays the same.
"""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass

from app.core.exceptions import RateLimitedError


@dataclass(frozen=True)
class Limit:
    requests: int
    per_seconds: int


# Default limits per route group.
LIMITS: dict[str, Limit] = {
    "auth": Limit(10, 60),
    "upload": Limit(10, 3600),
    "analysis": Limit(30, 3600),
    "assistant": Limit(30, 60),
    "default": Limit(120, 60),
}


class RateLimiter:
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def hit(self, key: str, limit: Limit) -> None:
        """Record one request for ``key`` or raise ``RateLimitedError``."""
        now = self._clock()
        with self._lock:
            window = self._hits[key]
            while window and window[0] <= now - limit.per_seconds:
                window.popleft()
            if len(window) >= limit.requests:
                retry = int(window[0] + limit.per_seconds - now) + 1
                raise RateLimitedError(max(1, retry))
            window.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


limiter = RateLimiter()


def enforce(group: str, subject: str) -> None:
    """Apply the limit of ``group`` to ``subject`` (a user id or client IP)."""
    limiter.hit(f"{group}:{subject}", LIMITS.get(group, LIMITS["default"]))

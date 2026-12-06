"""Redis client with a dict fallback, so local runs and tests need no Redis.

``get_cache()`` returns a ``RedisCache`` when ``REDIS_URL`` answers a ping, and
an in-memory ``MemoryCache`` otherwise. Both share the small interface below.
"""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Any, Protocol

logger = logging.getLogger(__name__)


class Cache(Protocol):
    def get_json(self, key: str) -> Any | None: ...

    def set_json(self, key: str, value: Any, ttl_seconds: int) -> None: ...

    def delete(self, key: str) -> None: ...

    def incr(self, key: str, ttl_seconds: int) -> int: ...


class MemoryCache:
    def __init__(self) -> None:
        self._data: dict[str, tuple[float, Any]] = {}

    def _live(self, key: str) -> Any | None:
        item = self._data.get(key)
        if item is None:
            return None
        if item[0] < time.monotonic():
            self._data.pop(key, None)
            return None
        return item[1]

    def get_json(self, key: str) -> Any | None:
        return self._live(key)

    def set_json(self, key: str, value: Any, ttl_seconds: int) -> None:
        self._data[key] = (time.monotonic() + ttl_seconds, json.loads(json.dumps(value)))

    def delete(self, key: str) -> None:
        self._data.pop(key, None)

    def incr(self, key: str, ttl_seconds: int) -> int:
        value = int(self._live(key) or 0) + 1
        expiry = self._data.get(key, (time.monotonic() + ttl_seconds, 0))[0]
        self._data[key] = (expiry, value)
        return value


class RedisCache:
    def __init__(self, client: Any) -> None:
        self._r = client

    def get_json(self, key: str) -> Any | None:
        raw = self._r.get(key)
        return None if raw is None else json.loads(raw)

    def set_json(self, key: str, value: Any, ttl_seconds: int) -> None:
        self._r.set(key, json.dumps(value), ex=ttl_seconds)

    def delete(self, key: str) -> None:
        self._r.delete(key)

    def incr(self, key: str, ttl_seconds: int) -> int:
        pipe = self._r.pipeline()
        pipe.incr(key)
        pipe.expire(key, ttl_seconds, nx=True)
        value, _ = pipe.execute()
        return int(value)


def get_cache(url: str | None = None) -> Cache:
    url = url or os.getenv("REDIS_URL", "")
    if url:
        try:
            import redis

            client = redis.Redis.from_url(url, socket_connect_timeout=1, decode_responses=True)
            client.ping()
            return RedisCache(client)
        except Exception as exc:  # pragma: no cover - depends on a live Redis
            logger.warning("Redis at %s unavailable (%s); using memory cache", url, exc)
    return MemoryCache()

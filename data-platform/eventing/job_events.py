"""Publish and consume job events.

``InMemoryBus`` delivers synchronously in-process (API + tests). ``RedisBus``
uses Redis pub/sub so the API can stream worker progress to the browser.
Events use the envelope ``{"topic": ..., "payload": ...}`` from
``shared.contracts.events``.
"""

from __future__ import annotations

import json
import logging
from collections import defaultdict
from collections.abc import Callable
from typing import Any

logger = logging.getLogger(__name__)
Handler = Callable[[dict[str, Any]], None]
CHANNEL = "cp:events"


class InMemoryBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = defaultdict(list)
        self.history: list[dict[str, Any]] = []

    def subscribe(self, topic: str, handler: Handler) -> None:
        """``topic`` may end with ``*`` to match a prefix (``job.*``)."""
        self._handlers[topic].append(handler)

    def publish(self, envelope: dict[str, Any]) -> None:
        self.history.append(envelope)
        topic = envelope["topic"]
        for pattern, handlers in list(self._handlers.items()):
            if pattern == topic or (pattern.endswith("*") and topic.startswith(pattern[:-1])):
                for handler in handlers:
                    try:
                        handler(envelope)
                    except Exception:  # one bad consumer must not stop the others
                        logger.exception("event handler failed for %s", topic)


class RedisBus:  # pragma: no cover - needs a live Redis
    def __init__(self, client: Any) -> None:
        self._r = client

    def publish(self, envelope: dict[str, Any]) -> None:
        self._r.publish(CHANNEL, json.dumps(envelope))

    def listen(self):
        pubsub = self._r.pubsub()
        pubsub.subscribe(CHANNEL)
        for message in pubsub.listen():
            if message.get("type") == "message":
                yield json.loads(message["data"])


bus = InMemoryBus()


def publish(event: Any) -> None:
    """Publish a ``shared.contracts.events.Event`` (or a ready envelope dict)."""
    envelope = event.envelope() if hasattr(event, "envelope") else event
    bus.publish(envelope)

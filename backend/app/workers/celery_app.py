"""Celery application, or an inline stand-in when no broker is configured."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from app.core.config import get_settings
from app.workers.schedules import BEAT_SCHEDULE

logger = logging.getLogger(__name__)


class InlineResult:
    def __init__(self, value: Any) -> None:
        self.value = value
        self.id = "inline"

    def get(self, timeout: float | None = None) -> Any:
        return self.value


class InlineTask:
    def __init__(self, fn: Callable[..., Any], name: str) -> None:
        self.fn = fn
        self.name = name

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        return self.fn(*args, **kwargs)

    def delay(self, *args: Any, **kwargs: Any) -> InlineResult:
        return InlineResult(self.fn(*args, **kwargs))

    def apply_async(
        self, args: tuple[Any, ...] = (), kwargs: dict[str, Any] | None = None, **_: Any
    ) -> InlineResult:
        return InlineResult(self.fn(*args, **(kwargs or {})))


class InlineApp:
    """Same decorator API as Celery; runs tasks synchronously in-process."""

    def __init__(self) -> None:
        self.tasks: dict[str, InlineTask] = {}
        self.conf: dict[str, Any] = {"beat_schedule": BEAT_SCHEDULE}

    def task(self, name: str | None = None, **_: Any) -> Callable[[Callable[..., Any]], InlineTask]:
        def wrap(fn: Callable[..., Any]) -> InlineTask:
            t = InlineTask(fn, name or fn.__name__)
            self.tasks[t.name] = t
            return t

        return wrap


def create_app() -> Any:
    settings = get_settings()
    if settings.celery_broker_url:
        try:
            from celery import Celery
        except ImportError:
            logger.warning("CELERY_BROKER_URL is set but celery is not installed; running inline")
        else:
            app = Celery(
                "creatorpilot",
                broker=settings.celery_broker_url,
                backend=settings.celery_broker_url,
                include=[
                    f"app.workers.tasks.{m}"
                    for m in (
                        "video_analysis_tasks",
                        "outcome_tracking_tasks",
                        "analytics_sync_tasks",
                        "rendering_tasks",
                        "publish_tasks",
                        "topic_refresh_tasks",
                    )
                ],
            )
            app.conf.update(
                task_acks_late=True,
                task_routes={"render.*": {"queue": "render"}},
                worker_prefetch_multiplier=1,
                task_time_limit=3600,
                beat_schedule=BEAT_SCHEDULE,
                timezone="UTC",
            )
            return app
    return InlineApp()


celery_app = create_app()

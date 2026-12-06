"""Outcome tracking: record real performance and score predictions against it."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import generate_id
from app.db.base import utc_now
from app.db.models import (
    CreatorBaseline,
    ModelPrediction,
    PerformanceObservation,
    User,
    Video,
)
from app.repositories import Repository

METRICS = ("views", "ctr", "avg_view_percentage", "avg_view_duration_s", "likes", "comments")


def _quantile(values: list[float], q: float) -> float:
    vals = sorted(values)
    if not vals:
        return 0.0
    pos = (len(vals) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(vals) - 1)
    return vals[lo] + (vals[hi] - vals[lo]) * (pos - lo)


def observation_to_dict(o: PerformanceObservation) -> dict[str, Any]:
    data = {m: getattr(o, m) for m in METRICS}
    data.update(
        id=o.id,
        video_id=o.video_id,
        observed_at=o.observed_at,
        hours_since_publish=o.hours_since_publish,
        retention_curve=o.retention_curve,
        source=o.source,
    )
    return data


class TrackingService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._videos = Repository(db, Video)

    def record(
        self,
        user: User,
        video_id: str,
        *,
        observed_at: datetime | None = None,
        source: str = "manual",
        **metrics: Any,
    ) -> dict[str, Any]:
        self._videos.get_owned(video_id, user.id)
        curve = metrics.pop("retention_curve", None) or []
        row = PerformanceObservation(
            id=generate_id("obs"),
            video_id=video_id,
            observed_at=observed_at or utc_now(),
            retention_curve=curve,
            source=source,
            **{k: v for k, v in metrics.items() if k in (*METRICS, "hours_since_publish")},
        )
        self._db.add(row)
        self._db.commit()
        for metric in ("views", "ctr", "avg_view_percentage"):
            if getattr(row, metric) is not None:
                self.update_baseline(user, metric)
        return observation_to_dict(row)

    def observations(self, user: User, video_id: str) -> list[dict[str, Any]]:
        self._videos.get_owned(video_id, user.id)
        rows = self._db.scalars(
            select(PerformanceObservation)
            .where(PerformanceObservation.video_id == video_id)
            .order_by(PerformanceObservation.observed_at)
        )
        return [observation_to_dict(r) for r in rows]

    def compare(self, user: User, video_id: str, metric: str = "views") -> dict[str, Any]:
        """Latest prediction for a video vs the latest measured value."""
        obs = self.observations(user, video_id)
        pred = self._db.scalar(
            select(ModelPrediction)
            .where(ModelPrediction.video_id == video_id, ModelPrediction.user_id == user.id)
            .order_by(ModelPrediction.created_at.desc())
        )
        actual = next((o[metric] for o in reversed(obs) if o.get(metric) is not None), None)
        if pred is None or actual is None:
            return {
                "metric": metric,
                "predicted": pred.value if pred else None,
                "actual": actual,
                "error": None,
                "within_interval": None,
            }
        within = None
        if pred.lower is not None and pred.upper is not None:
            within = pred.lower <= actual <= pred.upper
        return {
            "metric": metric,
            "model_id": pred.model_id,
            "predicted": pred.value,
            "actual": actual,
            "error": round(actual - pred.value, 4),
            "abs_pct_error": round(abs(actual - pred.value) / abs(actual), 4) if actual else None,
            "within_interval": within,
        }

    def update_baseline(self, user: User, metric: str) -> CreatorBaseline:
        values = [
            float(v)
            for v in self._db.scalars(
                select(getattr(PerformanceObservation, metric))
                .join(Video, Video.id == PerformanceObservation.video_id)
                .where(
                    Video.user_id == user.id, getattr(PerformanceObservation, metric).is_not(None)
                )
            )
        ]
        row = self._db.scalar(
            select(CreatorBaseline).where(
                CreatorBaseline.user_id == user.id, CreatorBaseline.metric == metric
            )
        )
        if row is None:
            row = CreatorBaseline(id=generate_id("bsl"), user_id=user.id, metric=metric, median=0.0)
            self._db.add(row)
        row.median = _quantile(values, 0.5)
        row.p25 = _quantile(values, 0.25)
        row.p75 = _quantile(values, 0.75)
        row.sample_size = len(values)
        self._db.commit()
        return row

    def baselines(self, user: User) -> list[dict[str, Any]]:
        rows = self._db.scalars(select(CreatorBaseline).where(CreatorBaseline.user_id == user.id))
        return [
            {
                "metric": r.metric,
                "median": r.median,
                "p25": r.p25,
                "p75": r.p75,
                "sample_size": r.sample_size,
            }
            for r in rows
        ]

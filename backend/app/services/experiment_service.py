"""Creator A/B tests with a frequentist and a Bayesian read-out.

Two-proportion z-test for the p-value, and Beta(1+c, 1+n-c) posteriors for the
probability each variant is best. A winner is declared only with enough
impressions per variant, so early noise is not reported as a result.
"""

from __future__ import annotations

import math
import random
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import BadRequestError
from app.core.security import generate_id
from app.db.base import utc_now
from app.db.models import Experiment, ExperimentResult, User
from app.repositories import Repository

MIN_IMPRESSIONS = 500
ALPHA = 0.05
DRAWS = 4000


def _phi(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def two_proportion_p(c1: int, n1: int, c2: int, n2: int) -> float | None:
    if n1 == 0 or n2 == 0:
        return None
    p = (c1 + c2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    z = (c2 / n2 - c1 / n1) / se
    return round(2 * (1 - _phi(abs(z))), 6)


def probability_best(variants: list[dict[str, Any]], seed: int = 7) -> dict[str, float]:
    rng = random.Random(seed)
    wins = dict.fromkeys((v["key"] for v in variants), 0)
    for _ in range(DRAWS):
        draws = {
            v["key"]: rng.betavariate(
                1 + v["conversions"], 1 + max(0, v["impressions"] - v["conversions"])
            )
            for v in variants
        }
        wins[max(draws, key=draws.__getitem__)] += 1
    return {k: round(n / DRAWS, 4) for k, n in wins.items()}


def experiment_to_dict(exp: Experiment) -> dict[str, Any]:
    return {
        "id": exp.id,
        "name": exp.name,
        "kind": exp.kind,
        "metric": exp.metric,
        "status": exp.status,
        "variants": exp.variants,
        "video_id": exp.video_id,
        "started_at": exp.started_at,
        "ended_at": exp.ended_at,
    }


class ExperimentService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._repo = Repository(db, Experiment)

    def create(
        self,
        user: User,
        *,
        name: str,
        kind: str,
        metric: str,
        variants: list[str],
        video_id: str | None = None,
    ) -> dict[str, Any]:
        keys = [chr(ord("A") + i) for i in range(len(variants))]
        exp = Experiment(
            id=generate_id("exp"),
            user_id=user.id,
            video_id=video_id,
            name=name,
            kind=kind,
            metric=metric,
            status="running",
            started_at=utc_now(),
            variants=[
                {"key": k, "label": label, "impressions": 0, "conversions": 0}
                for k, label in zip(keys, variants, strict=True)
            ],
        )
        return experiment_to_dict(self._repo.add(exp))

    def list(self, user: User) -> list[dict[str, Any]]:
        return [experiment_to_dict(e) for e in self._repo.list_owned(user.id)]

    def get(self, user: User, exp_id: str) -> dict[str, Any]:
        return experiment_to_dict(self._repo.get_owned(exp_id, user.id))

    def record(
        self, user: User, exp_id: str, variant: str, impressions: int, conversions: int
    ) -> dict[str, Any]:
        exp = self._repo.get_owned(exp_id, user.id)
        if exp.status != "running":
            raise BadRequestError("This experiment is no longer running.", code="experiment_closed")
        variants = [dict(v) for v in exp.variants]
        target = next((v for v in variants if v["key"] == variant or v["label"] == variant), None)
        if target is None:
            raise BadRequestError(f"Unknown variant {variant!r}.", code="unknown_variant")
        target["impressions"] += impressions
        target["conversions"] += conversions
        if target["conversions"] > target["impressions"]:
            raise BadRequestError("Conversions cannot exceed impressions.", code="invalid_counts")
        exp.variants = variants  # reassign so the JSON column is marked dirty
        self._db.commit()
        return experiment_to_dict(exp)

    def evaluate(self, user: User, exp_id: str) -> dict[str, Any]:
        exp = self._repo.get_owned(exp_id, user.id)
        variants = list(exp.variants)
        base = variants[0]
        best = max(
            variants, key=lambda v: v["conversions"] / v["impressions"] if v["impressions"] else 0
        )
        p = two_proportion_p(
            base["conversions"], base["impressions"], best["conversions"], best["impressions"]
        )
        pbest = probability_best(variants)
        rate = lambda v: v["conversions"] / v["impressions"] if v["impressions"] else 0.0  # noqa: E731
        lift = (rate(best) - rate(base)) / rate(base) if rate(base) else None
        enough = all(v["impressions"] >= MIN_IMPRESSIONS for v in variants)
        decided = enough and best is not base and p is not None and p < ALPHA
        if decided:
            message = f"Variant {best['key']} wins: {lift:+.1%} {exp.metric} (p={p:.3f})."
            exp.status, exp.ended_at = "decided", utc_now()
        elif not enough:
            message = f"Keep running: each variant needs {MIN_IMPRESSIONS} impressions."
        else:
            message = "No significant difference yet."
        result = ExperimentResult(
            id=generate_id("exr"),
            experiment_id=exp.id,
            winner=best["key"] if decided else None,
            lift=lift,
            p_value=p,
            probability_best=pbest.get(best["key"]),
            per_variant=variants,
            is_final=decided,
        )
        self._db.add(result)
        self._db.commit()
        return {
            "experiment_id": exp.id,
            "winner": result.winner,
            "lift": lift,
            "p_value": p,
            "probability_best": pbest,
            "is_final": decided,
            "message": message,
        }

    def results(self, user: User, exp_id: str) -> list[dict[str, Any]]:
        self._repo.get_owned(exp_id, user.id)
        rows = self._db.scalars(
            select(ExperimentResult)
            .where(ExperimentResult.experiment_id == exp_id)
            .order_by(ExperimentResult.created_at.desc())
        )
        return [
            {
                "winner": r.winner,
                "lift": r.lift,
                "p_value": r.p_value,
                "is_final": r.is_final,
                "created_at": r.created_at,
            }
            for r in rows
        ]

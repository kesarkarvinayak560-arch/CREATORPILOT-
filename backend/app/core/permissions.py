"""Plan-based permissions: which features each plan may use, and monthly limits.

Pure functions over plan names, so the API layer and services can both check
them without a database. Limits match the pricing in docs/business_model.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from app.core.exceptions import PermissionDeniedError


class Plan(StrEnum):
    FREE = "free"
    CREATOR = "creator"
    PRO = "pro"


class Feature(StrEnum):
    VIDEO_ANALYSIS = "video_analysis"
    SCRIPT_ANALYSIS = "script_analysis"
    THUMBNAIL_CHECK = "thumbnail_check"
    REPURPOSING = "repurposing"
    PUBLISH = "publish"
    ASSISTANT = "assistant"
    EXPERIMENTS = "experiments"
    COMPETITORS = "competitors"
    ANALYTICS_SYNC = "analytics_sync"


@dataclass(frozen=True)
class PlanPolicy:
    features: frozenset[Feature]
    monthly_limits: dict[Feature, int]
    max_video_minutes: int


_ALL = frozenset(Feature)
POLICIES: dict[Plan, PlanPolicy] = {
    Plan.FREE: PlanPolicy(
        features=frozenset(
            {
                Feature.VIDEO_ANALYSIS,
                Feature.SCRIPT_ANALYSIS,
                Feature.THUMBNAIL_CHECK,
                Feature.ASSISTANT,
                Feature.COMPETITORS,
            }
        ),
        monthly_limits={
            Feature.VIDEO_ANALYSIS: 3,
            Feature.SCRIPT_ANALYSIS: 10,
            Feature.THUMBNAIL_CHECK: 20,
            Feature.ASSISTANT: 30,
            Feature.COMPETITORS: 3,
        },
        max_video_minutes=15,
    ),
    Plan.CREATOR: PlanPolicy(
        features=_ALL - {Feature.EXPERIMENTS},
        monthly_limits={Feature.VIDEO_ANALYSIS: 30, Feature.REPURPOSING: 10, Feature.PUBLISH: 30},
        max_video_minutes=60,
    ),
    Plan.PRO: PlanPolicy(features=_ALL, monthly_limits={}, max_video_minutes=180),
}


def policy_for(plan: str) -> PlanPolicy:
    try:
        return POLICIES[Plan(plan)]
    except ValueError:
        return POLICIES[Plan.FREE]


def can_use(plan: str, feature: Feature) -> bool:
    return feature in policy_for(plan).features


def require_feature(plan: str, feature: Feature) -> None:
    if not can_use(plan, feature):
        name = feature.value.replace("_", " ").capitalize()
        raise PermissionDeniedError(
            f"{name} is not part of the {plan} plan.",
            title="Upgrade needed",
            code="plan_feature_locked",
        )


def monthly_limit(plan: str, feature: Feature) -> int | None:
    """Monthly allowance, or ``None`` when unlimited (or the feature is locked)."""
    return policy_for(plan).monthly_limits.get(feature)


def check_video_length(plan: str, duration_s: float) -> None:
    limit = policy_for(plan).max_video_minutes
    if duration_s > limit * 60:
        raise PermissionDeniedError(
            f"Videos up to {limit} minutes can be analysed on the {plan} plan.",
            title="Video too long",
            code="video_too_long",
        )

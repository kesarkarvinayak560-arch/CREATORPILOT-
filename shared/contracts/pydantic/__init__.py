"""Pydantic v2 contract models, one module per entity (see the CIOS spec)."""

from __future__ import annotations

from shared.contracts.pydantic.analysis_result import AnalysisResult, DropOffSegment, ScorePart
from shared.contracts.pydantic.assistant_message import AssistantMessage, Citation
from shared.contracts.pydantic.audience import AudienceInsights, AudienceSegment
from shared.contracts.pydantic.clip_project import ClipCandidate, ClipProject
from shared.contracts.pydantic.competitor import CompetitorChannel, ContentGap
from shared.contracts.pydantic.creator import CreatorProfile
from shared.contracts.pydantic.experiment import Experiment, ExperimentResult, Variant
from shared.contracts.pydantic.features import ScriptFeatures, ThumbnailFeatures, VideoFeatures
from shared.contracts.pydantic.job_status import JobStatus
from shared.contracts.pydantic.outcome import Outcome
from shared.contracts.pydantic.packaging import PackagingReport, ThumbnailCheck, TitleVariant
from shared.contracts.pydantic.prediction import Prediction
from shared.contracts.pydantic.recommendation import Recommendation
from shared.contracts.pydantic.script_analysis import ScriptAnalysis
from shared.contracts.pydantic.topic_opportunity import Signal, TopicOpportunity
from shared.contracts.pydantic.video import Video

ALL_MODELS = (
    AnalysisResult,
    AssistantMessage,
    AudienceInsights,
    ClipProject,
    CompetitorChannel,
    CreatorProfile,
    Experiment,
    ExperimentResult,
    JobStatus,
    Outcome,
    PackagingReport,
    Prediction,
    Recommendation,
    ScriptAnalysis,
    ScriptFeatures,
    ThumbnailFeatures,
    TopicOpportunity,
    Video,
    VideoFeatures,
)

__all__ = [m.__name__ for m in ALL_MODELS] + [
    "AudienceSegment",
    "Citation",
    "ClipCandidate",
    "ContentGap",
    "DropOffSegment",
    "ScorePart",
    "Signal",
    "ThumbnailCheck",
    "TitleVariant",
    "Variant",
    "ALL_MODELS",
]

"""SQLAlchemy models, one module per table group (CIOS layout).

Importing this package registers every table on ``Base.metadata`` and keeps
``from app.db.models import User`` working for existing code.
"""

from __future__ import annotations

from app.db.models.analysis_job import ProcessingJob
from app.db.models.assistant_conversation import AssistantConversation
from app.db.models.assistant_message import AssistantMessage
from app.db.models.audience_insight import AudienceInsight
from app.db.models.audit_log import AuditLog
from app.db.models.channel import Channel
from app.db.models.clip_project import ClipProject
from app.db.models.competitor_snapshot import CompetitorSnapshot
from app.db.models.connected_account import ConnectedAccount
from app.db.models.creator_baseline import CreatorBaseline
from app.db.models.creator_profile import UserPreferences
from app.db.models.data_source_record import DataSourceRecord
from app.db.models.deletion_request import DeletionRequest
from app.db.models.experiment import Experiment
from app.db.models.experiment_result import ExperimentResult
from app.db.models.export_job import ExportJob
from app.db.models.feature_snapshot import FeatureSnapshot
from app.db.models.model_evaluation_run import ModelEvaluationRun
from app.db.models.model_prediction import ModelPrediction
from app.db.models.model_version import ModelVersion
from app.db.models.niche_source import NicheSource
from app.db.models.notification_preference import NotificationPreference
from app.db.models.oauth_state import OAuthCode, OAuthState
from app.db.models.packaging_variant import PackagingVariant, ThumbnailAudit
from app.db.models.performance_observation import PerformanceObservation
from app.db.models.publish_job import PublishJob
from app.db.models.recommendation import ContentKitRecord, Recommendation
from app.db.models.script_analysis import ScriptAnalysis
from app.db.models.topic_opportunity import IdeaRecord
from app.db.models.user import RevokedToken, UsageRecord, User
from app.db.models.video import Video
from app.db.models.video_analysis import VideoAnalysis
from app.db.models.video_asset import VideoAsset

__all__ = [
    "AssistantConversation",
    "AssistantMessage",
    "AudienceInsight",
    "AuditLog",
    "Channel",
    "ClipProject",
    "CompetitorSnapshot",
    "ConnectedAccount",
    "ContentKitRecord",
    "CreatorBaseline",
    "DataSourceRecord",
    "DeletionRequest",
    "Experiment",
    "ExperimentResult",
    "ExportJob",
    "FeatureSnapshot",
    "IdeaRecord",
    "ModelEvaluationRun",
    "ModelPrediction",
    "ModelVersion",
    "NicheSource",
    "NotificationPreference",
    "OAuthCode",
    "OAuthState",
    "PackagingVariant",
    "PerformanceObservation",
    "ProcessingJob",
    "PublishJob",
    "Recommendation",
    "RevokedToken",
    "ScriptAnalysis",
    "ThumbnailAudit",
    "UsageRecord",
    "User",
    "UserPreferences",
    "Video",
    "VideoAnalysis",
    "VideoAsset",
]

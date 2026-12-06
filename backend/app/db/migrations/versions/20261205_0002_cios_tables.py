"""CIOS tables: videos, predictions, outcomes, experiments, assistant, privacy.

Creates the 27 tables added with the ``app.db.models`` package split. The tables
are built from the model definitions at this revision, in dependency order, so
the migration and the ORM cannot drift apart.

Revision ID: 20261205_0002
Revises: 20261202_0001
Create Date: 2026-12-05 00:00:00+00:00
"""

from __future__ import annotations

from alembic import op

import app.db.models  # noqa: F401 - registers every table on Base.metadata
from app.db.base import Base

revision = "20261205_0002"
down_revision = "20261202_0001"
branch_labels = None
depends_on = None

NEW_TABLES = (
    "connected_accounts",
    "videos",
    "video_assets",
    "video_analyses",
    "feature_snapshots",
    "model_versions",
    "model_predictions",
    "performance_observations",
    "creator_baselines",
    "model_evaluation_runs",
    "script_analyses",
    "packaging_variants",
    "recommendations",
    "data_source_records",
    "audience_insights",
    "competitor_snapshots",
    "experiments",
    "experiment_results",
    "clip_projects",
    "export_jobs",
    "publish_jobs",
    "assistant_conversations",
    "assistant_messages",
    "niche_sources",
    "notification_preferences",
    "deletion_requests",
    "audit_logs",
)


def _tables():
    wanted = [name for name in NEW_TABLES if name in Base.metadata.tables]
    # sorted_tables is topologically ordered, so parents come before children.
    return [t for t in Base.metadata.sorted_tables if t.name in wanted]


def upgrade() -> None:
    bind = op.get_bind()
    for table in _tables():
        table.create(bind=bind, checkfirst=True)


def downgrade() -> None:
    bind = op.get_bind()
    for table in reversed(_tables()):
        table.drop(bind=bind, checkfirst=True)

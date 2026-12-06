"""Shared fixtures for the cross-module suites."""

from __future__ import annotations

import json
import os
from collections.abc import Generator
from pathlib import Path

import pytest

os.environ.setdefault("LLM_PROVIDER", "offline")

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def load_fixture(name: str):
    path = FIXTURES / name
    return (
        json.loads(path.read_text(encoding="utf-8"))
        if path.suffix == ".json"
        else path.read_text(encoding="utf-8")
    )


@pytest.fixture
def api_client(tmp_path: Path) -> Generator:
    from fastapi.testclient import TestClient

    from app.core.config import Settings
    from app.db.session import reset_runtime
    from app.main import create_app

    db_file = tmp_path / "it.db"
    settings = Settings(
        app_env="test",
        database_url=f"sqlite:///{db_file.as_posix()}",
        db_fallback_to_sqlite=False,
        redis_url="",
        data_dir=tmp_path / "data",
        model_dir=tmp_path / "models",
        sqlite_fallback_path=db_file,
        secret_key="integration-secret-key-at-least-32-bytes",
        youtube_api_key="",
        news_api_key="",
        rss_feed_urls="",
    )
    with TestClient(create_app(settings)) as client:
        yield client
    reset_runtime()

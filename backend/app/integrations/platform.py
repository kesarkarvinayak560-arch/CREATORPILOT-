"""Bridge to the repository-level packages the backend composes.

``shared/`` (contracts), ``data-platform/`` (cache, object storage, events),
``llm_gateway/``, ``intelligence/`` and ``recommendation-engine/`` live at the
repository root and are not installed. This puts them on the import path once
and registers ``ml-engine/src`` as ``ml_engine``.
"""

from __future__ import annotations

import sys
from functools import lru_cache

from app.recommendations import REPO_ROOT, _ensure_source_roots, _register_ml_engine


@lru_cache(maxsize=1)
def ensure_repo_packages() -> None:
    _ensure_source_roots()
    platform_dir = REPO_ROOT / "data-platform"
    if platform_dir.is_dir() and str(platform_dir) not in sys.path:
        sys.path.insert(0, str(platform_dir))
    try:
        _register_ml_engine()
    except ModuleNotFoundError:  # pragma: no cover - ml-engine checkout missing
        pass

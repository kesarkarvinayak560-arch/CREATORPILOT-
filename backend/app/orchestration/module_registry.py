"""The eight CIOS intelligence modules and their entry points."""

from __future__ import annotations

import importlib
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from app.integrations.platform import ensure_repo_packages


@dataclass(frozen=True)
class ModuleSpec:
    key: str
    number: int
    title: str
    entry: str  # "package.module:function"
    owner: str


MODULES: tuple[ModuleSpec, ...] = (
    ModuleSpec(
        "content",
        1,
        "Content intelligence",
        "intelligence.module_01_content_intelligence.pipeline:analyse_video_content",
        "M2",
    ),
    ModuleSpec(
        "script",
        1,
        "Script early check",
        "intelligence.module_01_content_intelligence.pipeline:analyse_script_content",
        "M2",
    ),
    ModuleSpec(
        "audience",
        2,
        "Audience intelligence",
        "intelligence.module_02_audience_intelligence.pipeline:analyse_audience",
        "M4",
    ),
    ModuleSpec(
        "competitor",
        3,
        "Competitor intelligence",
        "intelligence.module_03_competitor_intelligence.pipeline:analyse_competitors",
        "M2",
    ),
    ModuleSpec(
        "packaging",
        4,
        "Packaging intelligence",
        "intelligence.module_04_packaging_intelligence.pipeline:analyse_packaging",
        "M2",
    ),
    ModuleSpec(
        "retention",
        5,
        "Retention intelligence",
        "intelligence.module_05_retention_intelligence.pipeline:analyse_retention",
        "M2",
    ),
    ModuleSpec(
        "repurposing",
        6,
        "Content repurposing",
        "intelligence.module_06_content_repurposing.pipeline:plan_clips",
        "M1",
    ),
    ModuleSpec(
        "radar",
        7,
        "Creator radar",
        "intelligence.module_07_creator_radar.pipeline:build_radar",
        "M2",
    ),
    ModuleSpec(
        "assistant",
        8,
        "Creator assistant",
        "intelligence.module_08_creator_assistant.assistant_service:AssistantService",
        "M4",
    ),
)
BY_KEY = {m.key: m for m in MODULES}


def load(key: str) -> Callable[..., Any]:
    if key not in BY_KEY:
        raise KeyError(f"unknown module {key!r}")
    ensure_repo_packages()
    module_name, attr = BY_KEY[key].entry.split(":")
    return getattr(importlib.import_module(module_name), attr)


def status() -> list[dict[str, Any]]:
    out = []
    for spec in MODULES:
        try:
            load(spec.key)
            ok, error = True, None
        except Exception as exc:  # report, do not crash the health page
            ok, error = False, f"{type(exc).__name__}: {exc}"
        out.append(
            {
                "key": spec.key,
                "number": spec.number,
                "title": spec.title,
                "owner": spec.owner,
                "available": ok,
                "error": error,
            }
        )
    return out

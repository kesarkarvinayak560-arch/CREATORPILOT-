"""Module 01 pipeline: interpret a video summary or a script into a review.

The score itself comes from ``quality_scoring`` (M2). This pipeline produces
the interpretable parts around it: hook, pacing, audio, visuals and story,
merged into a timestamped review with a top-3 fixes list.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from intelligence.module_01_content_intelligence.audio_interpretation import interpret_audio
from intelligence.module_01_content_intelligence.hook_analysis import analyse_hook
from intelligence.module_01_content_intelligence.pacing_interpretation import interpret_pacing
from intelligence.module_01_content_intelligence.script_analysis import analyse_script
from intelligence.module_01_content_intelligence.storytelling import analyse_story
from intelligence.module_01_content_intelligence.timestamp_feedback import build_review
from intelligence.module_01_content_intelligence.visual_interpretation import interpret_visuals

MODULE_ID = "module_01_content_intelligence"


def _get(obj: Any, key: str, default: Any = None) -> Any:
    return obj.get(key, default) if isinstance(obj, Mapping) else getattr(obj, key, default)


def analyse_video_content(summary: Any) -> dict[str, Any]:
    """``summary``: backend ``VideoFeatureSummary`` or a dict with the same fields."""
    duration = float(_get(summary, "duration_seconds", 0.0) or 0.0)
    window = float(_get(summary, "window_seconds", 5) or 5)
    title = _get(summary, "title")
    segments = list(_get(summary, "transcript_segments", []) or [])
    hook = analyse_hook(segments, title=title)
    pacing = interpret_pacing(segments, duration)
    audio = interpret_audio(
        _get(summary, "audio_rms_windows", []) or [],
        window_s=window,
        silence_ratio=float(_get(summary, "silence_ratio", 0.0) or 0.0),
    )
    visual = interpret_visuals(
        _get(summary, "visual_motion_windows", []) or [],
        window_s=window,
        static_stretches=_get(summary, "static_stretch_windows", []) or [],
    )
    story = analyse_story(
        [{"start_s": s.get("start_seconds", 0), "text": s.get("text", "")} for s in segments],
        duration,
    )
    notes = [*hook.notes, *pacing["notes"], *audio["notes"], *visual["notes"], *story["notes"]]
    return {
        "module": MODULE_ID,
        "input": "video",
        "duration_s": duration,
        "hook": hook.to_dict(),
        "pacing": pacing,
        "audio": audio,
        "visual": visual,
        "story": story,
        "review": build_review(notes),
    }


def analyse_script_content(script: str, *, title: str | None = None) -> dict[str, Any]:
    report = analyse_script(script, title=title)
    segments = [
        {"start_seconds": s.start_s, "end_seconds": s.end_s, "text": s.text}
        for s in report.sentences
    ]
    hook = analyse_hook(segments, title=title)
    pacing = interpret_pacing(segments, report.estimated_duration_s)
    story = analyse_story(
        [{"start_s": s.start_s, "text": s.text} for s in report.sentences],
        report.estimated_duration_s,
    )
    notes = [*hook.notes, *story["notes"]]
    for idx in report.long_sentences[:3]:
        s = report.sentences[idx]
        notes.append({"at_s": s.start_s, "kind": "fix", "text": "Split this long sentence in two."})
    if report.repeated_terms and report.sentences:
        middle = report.sentences[len(report.sentences) // 2].start_s
        terms = ", ".join(report.repeated_terms[:4])
        notes.append(
            {"at_s": middle, "kind": "fix", "text": f"Repeated terms: {terms}. Vary or cut."}
        )
    script_data = report.to_dict()
    script_data["sentences"] = []
    return {
        "module": MODULE_ID,
        "input": "script",
        "duration_s": report.estimated_duration_s,
        "script": script_data,
        "hook": hook.to_dict(),
        "pacing": pacing,
        "story": story,
        "review": build_review(notes),
    }

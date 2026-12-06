"""Module 06 pipeline: transcript (+ audio, faces) -> planned vertical clips.

Steps from the research doc: transcribe (M1) -> find 20-60 s moments ->
score -> reframe to 9:16 -> captions -> packaging. Rendering the MP4s is
done by the backend (``app.services.clip_renderer``) inside the repurposing job.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_06_content_repurposing.caption_timing import (
    build_cues,
    words_from_segments,
)
from intelligence.module_06_content_repurposing.clip_planner import package_clip, select_clips
from intelligence.module_06_content_repurposing.clip_scorer import score_segment
from intelligence.module_06_content_repurposing.reframing import plan_crop
from intelligence.module_06_content_repurposing.segment_finder import find_segments

MODULE_ID = "module_06_content_repurposing"


def plan_clips(
    transcript: Sequence[dict[str, Any]],
    *,
    niche: str = "",
    k: int = 5,
    rms: Sequence[float] = (),
    window_s: float = 5.0,
    faces: Sequence[dict[str, Any]] = (),
    src_w: int = 1920,
    src_h: int = 1080,
    caption_style: str = "bold",
) -> dict[str, Any]:
    segments = find_segments(transcript)
    scored = [score_segment(s, rms=rms, window_s=window_s) for s in segments]
    chosen = select_clips(scored, k=k)
    words = words_from_segments(transcript)
    clips = []
    for i, clip in enumerate(chosen):
        item = package_clip(clip, niche=niche, index=i)
        item["crop"] = plan_crop(
            faces, src_w=src_w, src_h=src_h, start_s=clip.start_s, end_s=clip.end_s
        )
        item["captions"] = build_cues(words, clip_start=clip.start_s, clip_end=clip.end_s)
        clips.append(item)
    return {
        "module": MODULE_ID,
        "aspect_ratio": "9:16",
        "caption_style": caption_style,
        "candidates_considered": len(segments),
        "clips": clips,
    }

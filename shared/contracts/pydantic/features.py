"""Feature summaries M1 produces and M2 scores (mirror of backend ports)."""

from __future__ import annotations

from pydantic import Field

from shared.contracts.pydantic._base import Contract


class TranscriptSegment(Contract):
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)
    text: str


class VideoFeatures(Contract):
    duration_seconds: float = Field(ge=0)
    width: int = Field(ge=0)
    height: int = Field(ge=0)
    fps: float = Field(ge=0)
    has_audio: bool
    window_seconds: int = Field(gt=0)
    audio_rms_windows: list[float] = Field(default_factory=list)
    visual_motion_windows: list[float] = Field(default_factory=list)
    silence_ratio: float = Field(default=0.0, ge=0, le=1)
    static_stretch_windows: list[tuple[float, float]] = Field(default_factory=list)
    peak_windows: list[tuple[float, float, float]] = Field(default_factory=list)
    transcript_segments: list[TranscriptSegment] = Field(default_factory=list)
    title: str | None = None
    niche: str = "Creator education"


class ScriptFeatures(Contract):
    word_count: int = Field(ge=0)
    estimated_duration_s: float = Field(ge=0)
    sentence_count: int = Field(ge=0)
    has_early_hook: bool
    has_greeting_fluff: bool
    title_overlap_ratio: float = Field(ge=0, le=1)
    repetition_ratio: float = Field(ge=0, le=1)
    section_word_counts: list[int] = Field(default_factory=list)
    hook_excerpt: str = ""
    payoff_in_last_quarter: bool = False
    title: str | None = None
    niche: str = "Creator education"


class ThumbnailFeatures(Contract):
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    aspect_ratio: float = Field(gt=0)
    contrast_spread: float = Field(ge=0, le=1)
    light_bg_contrast: float = Field(ge=0, le=1)
    dark_bg_contrast: float = Field(ge=0, le=1)
    center_focus_ratio: float = Field(ge=0)
    small_readability_score: float = Field(ge=0, le=1)
    bottom_right_clutter: float = Field(ge=0, le=1)
    face_count: int = Field(ge=0)
    max_face_area_ratio: float = Field(ge=0, le=1)
    text_edge_density: float = Field(ge=0, le=1)
    estimated_word_load: int = Field(ge=0)
    title: str | None = None

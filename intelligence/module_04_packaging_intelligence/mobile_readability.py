"""Will the thumbnail read at phone size (about 168x94 px in a feed)?"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

FEED_WIDTH_PX = 168
MAX_WORDS = 4


def _getter(features: Any):
    if isinstance(features, Mapping):
        return features.get
    return lambda key, default=None: getattr(features, key, default)


def mobile_readability(features: Mapping[str, Any] | Any) -> dict[str, Any]:
    get = _getter(features)
    words = int(get("estimated_word_load", 0) or 0)
    small = float(get("small_readability_score", 0.5) or 0.0)
    face = float(get("max_face_area_ratio", 0.0) or 0.0)
    scale = FEED_WIDTH_PX / max(1, int(get("width", 1280) or 1280))
    word_pts = 1.0 if words <= MAX_WORDS else max(0.0, 1 - (words - MAX_WORDS) * 0.2)
    face_pts = (1.0 if face >= 0.08 else face / 0.08) if face else 0.6
    score = int(round(100 * (0.5 * small + 0.3 * word_pts + 0.2 * face_pts)))
    notes = []
    if words > MAX_WORDS:
        notes.append(f"About {words} words; keep it to {MAX_WORDS} or fewer for phones.")
    if small < 0.5:
        notes.append("Detail is lost when shrunk; use larger shapes and text.")
    if 0 < face < 0.08:
        notes.append("Face is small at feed size; crop tighter.")
    return {"score": score, "scale": round(scale, 3), "notes": notes}

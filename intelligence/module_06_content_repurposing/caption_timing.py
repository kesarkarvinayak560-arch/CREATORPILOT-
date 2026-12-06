"""Split words into short caption cues with per-word highlight timing."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


def words_from_segments(segments: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Use word timings when present; otherwise spread each segment's words evenly."""
    out: list[dict[str, Any]] = []
    for seg in segments:
        if seg.get("words"):
            out.extend(
                {"word": w["word"], "start": float(w["start"]), "end": float(w["end"])}
                for w in seg["words"]
            )
            continue
        words = str(seg.get("text", "")).split()
        if not words:
            continue
        s, e = float(seg.get("start_seconds", 0)), float(seg.get("end_seconds", 0))
        step = (e - s) / len(words)
        out.extend(
            {"word": w, "start": s + i * step, "end": s + (i + 1) * step}
            for i, w in enumerate(words)
        )
    return out


def _relative(words: Sequence[dict[str, Any]], offset: float) -> dict[str, Any]:
    return {
        "start": round(words[0]["start"] - offset, 3),
        "end": round(words[-1]["end"] - offset, 3),
        "text": " ".join(w["word"] for w in words),
        "words": [
            {
                "word": w["word"],
                "start": round(w["start"] - offset, 3),
                "end": round(w["end"] - offset, 3),
            }
            for w in words
        ],
    }


def build_cues(
    words: Sequence[dict[str, Any]],
    *,
    clip_start: float = 0.0,
    clip_end: float | None = None,
    max_words: int = 3,
    max_chars: int = 24,
    max_duration: float = 2.5,
) -> list[dict[str, Any]]:
    """Cues relative to the clip start: ``[{start, end, text, words}]``."""
    inside = [
        w
        for w in words
        if w["start"] >= clip_start and (clip_end is None or w["end"] <= clip_end + 1e-6)
    ]
    cues: list[dict[str, Any]] = []
    cur: list[dict[str, Any]] = []
    for w in inside:
        text_len = len(" ".join(x["word"] for x in [*cur, w]))
        too_long = cur and (
            len(cur) >= max_words
            or text_len > max_chars
            or w["end"] - cur[0]["start"] > max_duration
        )
        if too_long:
            cues.append(_relative(cur, clip_start))
            cur = []
        cur.append(w)
        if w["word"].endswith((".", "!", "?")):
            cues.append(_relative(cur, clip_start))
            cur = []
    if cur:
        cues.append(_relative(cur, clip_start))
    return cues


def to_srt(cues: Sequence[dict[str, Any]]) -> str:
    def ts(t: float) -> str:
        ms = int(round(t * 1000))
        h, ms = divmod(ms, 3_600_000)
        m, ms = divmod(ms, 60_000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    return "\n".join(
        f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues, 1)
    )

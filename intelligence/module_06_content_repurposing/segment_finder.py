"""Find 20-60 second candidate moments, snapped to sentence boundaries."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

MIN_S = 20.0
MAX_S = 60.0


@dataclass
class Segment:
    start_s: float
    end_s: float
    text: str
    sentences: list[dict[str, Any]] = field(default_factory=list)

    @property
    def duration(self) -> float:
        return self.end_s - self.start_s


def _sentence(buf: Sequence[dict[str, Any]]) -> dict[str, Any]:
    return {
        "start_s": float(buf[0].get("start_seconds", 0)),
        "end_s": float(buf[-1].get("end_seconds", 0)),
        "text": " ".join(str(b.get("text", "")).strip() for b in buf),
    }


def sentences_from_transcript(segments: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge transcript segments into sentences (a sentence ends with . ! or ?)."""
    out: list[dict[str, Any]] = []
    buf: list[dict[str, Any]] = []
    for seg in segments:
        buf.append(seg)
        if str(seg.get("text", "")).strip().endswith((".", "!", "?")):
            out.append(_sentence(buf))
            buf = []
    if buf:
        out.append(_sentence(buf))
    return out


def find_segments(
    transcript: Sequence[dict[str, Any]], *, min_s: float = MIN_S, max_s: float = MAX_S
) -> list[Segment]:
    """Every sentence-aligned window between ``min_s`` and ``max_s`` long."""
    sentences = sentences_from_transcript(transcript)
    found: list[Segment] = []
    for i in range(len(sentences)):
        for j in range(i, len(sentences)):
            dur = sentences[j]["end_s"] - sentences[i]["start_s"]
            if dur > max_s:
                break
            if dur >= min_s:
                chunk = sentences[i : j + 1]
                text = " ".join(s["text"] for s in chunk)
                found.append(Segment(chunk[0]["start_s"], chunk[-1]["end_s"], text, chunk))
    return found

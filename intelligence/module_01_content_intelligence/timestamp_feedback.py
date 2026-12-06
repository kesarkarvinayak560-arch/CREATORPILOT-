"""Merge notes from every analyser into one timestamped review.

Every point is tied to a moment (the research doc: generic feedback is what
makes creators stop trusting tools). Notes within a few seconds that say the
same thing are merged; fixes get a priority so a "top 3 fixes" summary can
be shown above the review.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from intelligence.text_utils import content_words, fmt_ts, jaccard

MERGE_WINDOW_S = 5.0


def build_review(notes: Iterable[dict[str, Any]], *, top_k: int = 3) -> dict[str, Any]:
    strengths: list[dict[str, Any]] = []
    fixes: list[dict[str, Any]] = []
    for note in sorted(notes, key=lambda n: float(n.get("at_s", 0))):
        target = strengths if note.get("kind") == "strength" else fixes
        at = float(note.get("at_s", 0))
        words = content_words(note["text"])
        dup = any(
            abs(float(x["at_s"]) - at) <= MERGE_WINDOW_S
            and jaccard(content_words(x["text"]), words) >= 0.5
            for x in target
        )
        if not dup:
            target.append({"at_s": round(at, 1), "time": fmt_ts(at), "text": note["text"]})
    # Earlier problems lose more viewers, so they rank first.
    for i, fix in enumerate(fixes, start=1):
        fix["priority"] = i
    return {"strengths": strengths, "fixes": fixes, "top_fixes": fixes[:top_k]}

"""Hook (first 5-15 seconds): does the opening earn the next minute?

Checks a question or open loop, a concrete promise that matches the title,
no greeting before the topic, and how fast the first topic word arrives.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Any

from intelligence.text_utils import clip01, content_words, fmt_ts

HOOK_WINDOW_S = 15.0
_QUESTION = re.compile(r"\?|\b(why|how|what if|ever wondered|did you know)\b", re.I)
_PROMISE = re.compile(r"\b(by the end|i'll show|you'll learn|here's how|in this video)\b", re.I)
_NUMBER = re.compile(r"\b\d+\b")
_GREETING = re.compile(r"\b(hey guys|hi everyone|welcome back|what's up|hello everyone)\b", re.I)
WEIGHTS = {
    "open_loop": 0.25,
    "promise": 0.2,
    "specific": 0.1,
    "no_greeting_first": 0.2,
    "topic_early": 0.25,
}


@dataclass
class HookReport:
    score: int
    window_s: float
    text: str
    first_topic_word_s: float | None
    checks: dict[str, bool] = field(default_factory=dict)
    notes: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def analyse_hook(
    segments: Sequence[dict[str, Any]],
    *,
    title: str | None = None,
    window_s: float = HOOK_WINDOW_S,
) -> HookReport:
    """``segments``: ``[{start_seconds, end_seconds, text}]`` (transcript or timed script)."""
    opening = [s for s in segments if float(s.get("start_seconds", 0)) < window_s]
    text = " ".join(str(s.get("text", "")) for s in opening).strip()
    title_terms = content_words(title or "")
    first_topic = None
    for seg in opening:
        if title_terms & content_words(str(seg.get("text", ""))):
            first_topic = float(seg.get("start_seconds", 0))
            break
    checks = {
        "open_loop": bool(_QUESTION.search(text)),
        "promise": bool(_PROMISE.search(text)),
        "specific": bool(_NUMBER.search(text)),
        "no_greeting_first": not _GREETING.search(text[:80]),
        "topic_early": first_topic is not None and first_topic <= 5.0,
    }
    score = int(round(100 * clip01(sum(WEIGHTS[k] for k, ok in checks.items() if ok))))
    notes: list[dict[str, Any]] = []
    if not checks["no_greeting_first"]:
        notes.append(
            {"at_s": 0, "kind": "fix", "text": "Cut the greeting and open with the question."}
        )
    if not checks["topic_early"]:
        at = first_topic if first_topic is not None else window_s
        notes.append(
            {
                "at_s": at,
                "kind": "fix",
                "text": f"The topic arrives at {fmt_ts(at)}; state it in the first 5 seconds.",
            }
        )
    if checks["open_loop"]:
        notes.append({"at_s": 0, "kind": "strength", "text": "Opens with a curiosity question."})
    return HookReport(score, window_s, text[:400], first_topic, checks, notes)

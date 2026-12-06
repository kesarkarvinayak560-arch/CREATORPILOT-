"""Score a candidate clip on hook, self-containment, emotion, payoff and energy."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Any

from intelligence.module_06_content_repurposing.segment_finder import Segment
from intelligence.text_utils import tokens

_HOOK = re.compile(r"\?|\b(why|how|secret|never|stop|mistake|truth|nobody|\d+)\b", re.I)
_DANGLING = re.compile(r"^(and|but|so|because|which|that|it|this|they|he|she)\b", re.I)
_PAYOFF = re.compile(
    r"\b(that's why|so the answer|turns out|the lesson|which means|finally)\b", re.I
)
EMOTION = frozenset(
    "amazing insane crazy love hate shocked scared incredible wild unbelievable huge "
    "terrible beautiful funny hilarious worst best".split()
)
WEIGHTS = {"hook": 0.3, "self_contained": 0.2, "emotion": 0.15, "payoff": 0.2, "energy": 0.15}


@dataclass
class ClipScore:
    start_s: float
    end_s: float
    text: str
    score: int
    parts: dict[str, float] = field(default_factory=dict)
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _energy(start: float, end: float, rms: Sequence[float], window_s: float) -> float:
    if not rms:
        return 0.5
    lo = int(start // window_s)
    hi = max(lo + 1, int(end // window_s))
    part = list(rms[lo:hi]) or [0.0]
    peak = max(rms) or 1.0
    return min(1.0, (sum(part) / len(part)) / peak * 1.3)


def score_segment(seg: Segment, *, rms: Sequence[float] = (), window_s: float = 5.0) -> ClipScore:
    first = seg.sentences[0]["text"] if seg.sentences else seg.text
    last = seg.sentences[-1]["text"] if seg.sentences else seg.text
    words = tokens(seg.text)
    if _PAYOFF.search(seg.text):
        payoff = 1.0
    else:
        payoff = 0.7 if last.endswith((".", "!")) else 0.3
    parts = {
        "hook": 1.0 if _HOOK.search(first) else 0.35,
        "self_contained": 0.2 if _DANGLING.match(first.strip()) else 1.0,
        "emotion": min(1.0, sum(w in EMOTION for w in words) / 2),
        "payoff": payoff,
        "energy": _energy(seg.start_s, seg.end_s, rms, window_s),
    }
    total = sum(WEIGHTS[k] * v for k, v in parts.items())
    if 25 <= seg.duration <= 45:
        total += 0.05  # sweet spot for Shorts and Reels
    reasons = []
    if parts["hook"] >= 1:
        reasons.append("Opens with a hook")
    if parts["self_contained"] >= 1:
        reasons.append("Makes sense on its own")
    if parts["payoff"] >= 1:
        reasons.append("Ends on a payoff")
    if parts["energy"] >= 0.8:
        reasons.append("High-energy delivery")
    return ClipScore(
        round(seg.start_s, 2),
        round(seg.end_s, 2),
        seg.text,
        int(round(100 * min(1.0, total))),
        {k: round(v, 3) for k, v in parts.items()},
        reasons,
    )

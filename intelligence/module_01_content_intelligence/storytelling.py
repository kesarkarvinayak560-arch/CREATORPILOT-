"""Story shape: setup, tension and payoff cues. Kept modest on purpose.

Humor, charisma and style are hard to judge automatically (see the research
doc), so this only reports structural cues and never scores personality.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

_SETUP = re.compile(r"\b(imagine|let me|first|the problem|here's the thing|story)\b", re.I)
_TENSION = re.compile(r"\b(but|however|until|suddenly|problem|mistake|failed|wrong)\b", re.I)
_PAYOFF = re.compile(
    r"\b(so that's|turns out|the answer|finally|result|lesson|which means)\b", re.I
)
_CTA = re.compile(r"\b(subscribe|comment|let me know|next video|link below)\b", re.I)


def analyse_story(sentences: Sequence[dict[str, Any]], duration_s: float) -> dict[str, Any]:
    """``sentences``: ``[{start_s, text}]``. Returns where each beat first appears."""

    def first(pattern: re.Pattern[str], after: float = 0.0) -> float | None:
        for s in sentences:
            if float(s.get("start_s", 0)) >= after and pattern.search(str(s.get("text", ""))):
                return float(s.get("start_s", 0))
        return None

    setup = first(_SETUP)
    tension = first(_TENSION, setup or 0.0)
    payoff = first(_PAYOFF, tension or 0.0)
    cta = first(_CTA)
    notes = []
    if payoff is None:
        notes.append(
            {
                "at_s": duration_s * 0.8,
                "kind": "fix",
                "text": "No clear payoff line; state the answer or lesson explicitly.",
            }
        )
    elif duration_s and payoff / duration_s > 0.9:
        notes.append(
            {"at_s": payoff, "kind": "fix", "text": "Payoff comes very late; tease it earlier."}
        )
    if cta is not None and duration_s and cta / duration_s < 0.2:
        notes.append(
            {
                "at_s": cta,
                "kind": "fix",
                "text": "Subscribe ask comes before any value; move it later.",
            }
        )
    has_arc = setup is not None and tension is not None and payoff is not None
    if has_arc:
        notes.append(
            {"at_s": setup, "kind": "strength", "text": "Clear setup, tension and payoff."}
        )
    beats = {"setup": setup, "tension": tension, "payoff": payoff, "cta": cta}
    return {"beats": beats, "has_arc": has_arc, "notes": notes}

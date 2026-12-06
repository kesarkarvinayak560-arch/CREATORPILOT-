"""Classify comments into questions, requests, praise and criticism, with sentiment."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from typing import Any

from intelligence.text_utils import tokens

_QUESTION = re.compile(r"\?|^(how|what|why|when|where|which|can|could|does|is|are)\b", re.I)
_REQUEST = re.compile(
    r"\b(please (make|do|cover)|can you (make|do|cover)|next video|part 2|do a video)\b", re.I
)
_TIMESTAMP = re.compile(r"\b(\d{1,2}):(\d{2})\b")
POSITIVE = frozenset(
    "love great amazing awesome helpful best thanks thank useful clear brilliant perfect good "
    "nice excellent favorite favourite wow insightful".split()
)
NEGATIVE = frozenset(
    "boring bad worst hate confusing wrong slow annoying clickbait waste misleading "
    "dislike terrible awful skip skipped".split()
)


@dataclass
class InterpretedComment:
    text: str
    kind: str  # question | request | praise | criticism | other
    sentiment: float  # -1..1
    timestamps_s: list[int] = field(default_factory=list)
    likes: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def sentiment(text: str) -> float:
    words = tokens(text)
    pos = sum(w in POSITIVE for w in words)
    neg = sum(w in NEGATIVE for w in words)
    return 0.0 if pos + neg == 0 else round((pos - neg) / (pos + neg), 3)


def interpret(text: str, likes: int = 0) -> InterpretedComment:
    s = sentiment(text)
    if _REQUEST.search(text):
        kind = "request"
    elif _QUESTION.search(text.strip()):
        kind = "question"
    elif s > 0.3:
        kind = "praise"
    elif s < -0.3:
        kind = "criticism"
    else:
        kind = "other"
    stamps = [int(m) * 60 + int(sec) for m, sec in _TIMESTAMP.findall(text)]
    return InterpretedComment(text.strip(), kind, s, stamps, likes)


def interpret_all(comments: Iterable[Any]) -> list[InterpretedComment]:
    """Accepts strings or dicts with ``text``/``textDisplay`` and ``likes``/``likeCount``."""
    out = []
    for c in comments:
        if isinstance(c, str):
            out.append(interpret(c))
            continue
        text = str(c.get("text") or c.get("textDisplay") or "")
        if text:
            out.append(interpret(text, int(c.get("likes") or c.get("likeCount") or 0)))
    return out

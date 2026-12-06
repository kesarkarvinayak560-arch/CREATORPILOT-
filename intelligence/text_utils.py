"""Small text helpers shared by the intelligence modules (stdlib only)."""

from __future__ import annotations

import re
from collections.abc import Iterable

STOPWORDS = frozenset(
    """a an and are as at be but by for from has have i in is it its of on or so that the
    this to was we were will with you your my our they them their he she his her not no do
    does did just very can could would should about into over than then there here what when
    which who how why all any some more most also been being if out up down off only own same
    too s t don now get got like really one two me us am im ive dont""".split()
)
_WORD = re.compile(r"[A-Za-z0-9']+")
_SENT = re.compile(r"(?<=[.!?])\s+|\n+")


def tokens(text: str) -> list[str]:
    return [w.lower().strip("'") for w in _WORD.findall(text or "") if w.strip("'")]


def content_words(text: str) -> set[str]:
    return {w for w in tokens(text) if w not in STOPWORDS and len(w) > 2}


def jaccard(a: Iterable[str], b: Iterable[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT.split(text or "") if s and s.strip()]


def fmt_ts(seconds: float) -> str:
    seconds = max(0, int(round(seconds)))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def clip01(value: float) -> float:
    return min(1.0, max(0.0, value))

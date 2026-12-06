"""Interests: the topics viewers keep mentioning (weighted by comment likes)."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence

from intelligence.module_02_audience_intelligence.comment_interpretation import (
    InterpretedComment,
)
from intelligence.text_utils import content_words, tokens

GENERIC = {"video", "videos", "channel", "thanks", "great", "love", "amazing", "helpful"}

#: Words that carry no topic: request verbs, praise, and common Hindi/Hinglish fillers
#: (Indian creators' comments mix these into English, so the English stopword list misses them).
FILLER = frozenset(
    """please plz pls make made need want use using next part upload waiting best nice
    good awesome bro sir bhai yaar kab kya kaise kyu kyun kyon hai hain tha thi thoda
    bahut bohot bhi aur mein par yeh woh aap aapka aapki aapke hum mera meri karo karna
    karte kijiye banao banaiye aayega aaega aana dekho dekha nahi nhi haan accha acha
    toh abhi wala wali wale""".split()
)

#: A two-word phrase must come up in this many comments to count as a shared interest;
#: otherwise every comment's own wording ("audio thoda low") shows up as an "interest".
MIN_PHRASE_COMMENTS = 2


def extract_interests(
    comments: Sequence[InterpretedComment], *, exclude: Sequence[str] = (), k: int = 10
) -> list[dict[str, float | str]]:
    skip = {w.lower() for w in exclude} | GENERIC | FILLER
    counts: Counter[str] = Counter()
    phrase_comments: Counter[str] = Counter()
    for c in comments:
        weight = 1.0 + min(5.0, c.likes / 10)
        vocab = content_words(c.text)
        words = [w for w in tokens(c.text) if w in vocab and w not in skip]
        for w in set(words):
            counts[w] += weight
        phrases = {f"{a} {b}" for a, b in zip(words, words[1:], strict=False)}
        for p in phrases:
            counts[p] += weight * 1.2
            phrase_comments[p] += 1
    for p, seen in phrase_comments.items():
        if seen < MIN_PHRASE_COMMENTS:
            del counts[p]
    total = sum(counts.values()) or 1.0
    picked: list[dict[str, float | str]] = []
    for term, n in counts.most_common(k * 3):
        if any(term in str(p["term"]) or str(p["term"]) in term for p in picked):
            continue
        picked.append({"term": term, "weight": round(n / total, 4)})
        if len(picked) >= k:
            break
    return picked

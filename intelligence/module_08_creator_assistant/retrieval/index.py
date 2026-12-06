"""BM25 index. One creator's briefs, analyses and videos fit easily in memory."""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from intelligence.text_utils import STOPWORDS, tokens


@dataclass
class Document:
    id: str
    text: str
    label: str = ""
    url: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)


def _terms(text: str) -> list[str]:
    return [t for t in tokens(text) if t not in STOPWORDS and len(t) > 1]


class Index:
    def __init__(self, docs: Iterable[Document] = (), *, k1: float = 1.4, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self.docs: list[Document] = []
        self._tf: list[Counter[str]] = []
        self._df: Counter[str] = Counter()
        for d in docs:
            self.add(d)

    def add(self, doc: Document) -> None:
        tf = Counter(_terms(doc.text))
        self.docs.append(doc)
        self._tf.append(tf)
        self._df.update(tf.keys())

    def search(self, query: str, k: int = 5) -> list[tuple[Document, float]]:
        if not self.docs:
            return []
        n = len(self.docs)
        avg = sum(sum(tf.values()) for tf in self._tf) / n or 1.0
        q = _terms(query)
        scored = []
        for doc, tf in zip(self.docs, self._tf, strict=True):
            length = sum(tf.values()) or 1
            s = 0.0
            for term in q:
                f = tf.get(term, 0)
                if not f:
                    continue
                idf = math.log(1 + (n - self._df[term] + 0.5) / (self._df[term] + 0.5))
                s += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / avg))
            if s > 0:
                scored.append((doc, round(s, 4)))
        return sorted(scored, key=lambda x: -x[1])[:k]

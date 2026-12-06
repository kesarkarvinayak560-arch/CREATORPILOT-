"""Script structure: length, sections, fluff, repetition and readability.

Works on plain text, so it powers the cheap pre-production "early check".
Sentence timestamps are estimated from a speaking rate, so every note can
still point at a moment ("around 0:40").
"""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass, field
from typing import Any

from intelligence.text_utils import content_words, split_sentences, tokens

WORDS_PER_MINUTE = 150
_GREETINGS = ("hey guys", "hi everyone", "welcome back", "what's up", "hello everyone")


@dataclass
class TimedSentence:
    index: int
    start_s: float
    end_s: float
    text: str


@dataclass
class ScriptReport:
    word_count: int
    sentence_count: int
    estimated_duration_s: float
    avg_sentence_words: float
    long_sentences: list[int]
    greeting_fluff: bool
    repetition_ratio: float
    repeated_terms: list[str]
    sections: list[dict[str, Any]]
    sentences: list[TimedSentence] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["sentences"] = data["sentences"][:200]
        return data


def time_sentences(script: str, wpm: int = WORDS_PER_MINUTE) -> list[TimedSentence]:
    out: list[TimedSentence] = []
    t = 0.0
    for i, sentence in enumerate(split_sentences(script)):
        dur = len(tokens(sentence)) / wpm * 60
        out.append(TimedSentence(i, round(t, 1), round(t + dur, 1), sentence))
        t += dur
    return out


def analyse_script(script: str, *, title: str | None = None) -> ScriptReport:
    sentences = time_sentences(script)
    words = tokens(script)
    lengths = [len(tokens(s.text)) for s in sentences] or [0]
    vocab = content_words(script)
    counts = Counter(w for w in words if w in vocab)
    title_terms = content_words(title or "")
    repeated = [w for w, n in counts.most_common(8) if n >= 4 and w not in title_terms]
    repeated_mass = sum(counts[w] for w in repeated)
    opening = " ".join(s.text for s in sentences[:2]).lower()
    # Four equal sections: intro / build / core / ending.
    sections = []
    if sentences:
        quarter = max(1, len(sentences) // 4)
        names = ("intro", "build", "core", "ending")
        for n, name in enumerate(names):
            chunk = sentences[n * quarter : (n + 1) * quarter if n < 3 else None]
            if chunk:
                sections.append(
                    {
                        "name": name,
                        "start_s": chunk[0].start_s,
                        "end_s": chunk[-1].end_s,
                        "words": sum(len(tokens(c.text)) for c in chunk),
                    }
                )
    return ScriptReport(
        word_count=len(words),
        sentence_count=len(sentences),
        estimated_duration_s=round(len(words) / WORDS_PER_MINUTE * 60, 1),
        avg_sentence_words=round(sum(lengths) / max(1, len(lengths)), 1),
        long_sentences=[s.index for s, n in zip(sentences, lengths, strict=False) if n > 30],
        greeting_fluff=any(g in opening for g in _GREETINGS),
        repetition_ratio=round(repeated_mass / max(1, len(words)), 3),
        repeated_terms=repeated,
        sections=sections,
        sentences=sentences,
    )

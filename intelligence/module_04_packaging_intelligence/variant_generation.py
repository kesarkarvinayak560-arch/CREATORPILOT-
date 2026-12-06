"""Title variants, one per angle: curiosity, benefit, number, question, contrarian, how-to, story.

Rule-based generation is the offline fallback; ``recommendation-engine``
asks the LLM gateway for 10-20 richer variants and falls back to these.
"""

from __future__ import annotations

from collections.abc import Sequence

ANGLE_TEMPLATES: dict[str, tuple[str, ...]] = {
    "curiosity": ("What nobody tells you about {topic}", "The truth about {topic}"),
    "benefit": (
        "{topic}: better results in half the time",
        "Master {topic} without wasting money",
    ),
    "number": ("{n} {topic} mistakes to avoid", "{n} things I learned about {topic}"),
    "question": ("Is {topic} worth it in {year}?", "Why does {topic} matter now?"),
    "contrarian": ("Stop doing {topic} like this", "{topic} is overrated. Here is why"),
    "how_to": ("How to start with {topic} (step by step)", "How to get good at {topic} fast"),
    "story": ("I tried {topic} for 30 days", "My honest {topic} journey"),
}


def generate_variants(
    topic: str,
    *,
    angles: Sequence[str] | None = None,
    per_angle: int = 2,
    n: int = 5,
    year: int = 2027,
) -> list[dict[str, str]]:
    topic = " ".join(topic.split()).strip().rstrip(".?!")
    if not topic:
        return []
    out = []
    for angle in angles or ANGLE_TEMPLATES:
        for tpl in ANGLE_TEMPLATES.get(angle, ())[:per_angle]:
            text = tpl.format(topic=topic, n=n, year=year)
            out.append({"text": text[0].upper() + text[1:], "angle": angle})
    return out

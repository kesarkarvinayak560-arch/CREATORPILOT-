from __future__ import annotations

from intelligence.module_02_audience_intelligence.comment_interpretation import interpret
from intelligence.module_02_audience_intelligence.pipeline import analyse_audience

COMMENTS = [
    {"text": "How do I start as a total beginner?", "likes": 40},
    {"text": "Please make a video on budget telescopes, part 2!", "likes": 12},
    "This was amazing and so helpful, thanks",
    "Boring section at 3:15, I skipped",
    "I tried this setup with my own tools and it worked",
]


def test_comment_kinds() -> None:
    assert interpret("Can you make a video on Mars?").kind == "request"
    assert interpret("Why is the sky blue?").kind == "question"
    assert interpret("Boring at 1:05").timestamps_s == [65]


def test_audience_insights_shape() -> None:
    out = analyse_audience(
        COMMENTS,
        stats={"views": 1000, "likes": 50, "comments": 5},
        baseline={"like_rate": 0.03},
        retention_curve=[(0, 1.0), (0.2, 0.7), (0.5, 0.6), (1.0, 0.4)],
        duration_s=300,
        niche="astronomy",
    )
    assert out["comment_count"] == 5
    assert out["questions"][0].startswith("How do I start")
    assert out["requests"]
    assert out["engagement"]["vs_baseline"]["like_rate"]["label"] == "above"
    sources = {d["source"] for d in out["disengagement"]}
    assert sources == {"retention", "comments"}
    assert out["segments"][0]["share"] > 0


def test_interests_skip_hinglish_filler_and_one_off_phrases() -> None:
    comments = [
        "Bhai part 2 kab aayega?",
        "Audio thoda low tha",
        "Please make a video on Shivaji Maharaj forts",
        "Shivaji Maharaj forts series please",
        "Raigad fort ka video banao",
    ]
    interests = analyse_audience(comments, niche="Indian history")["interests"]

    assert "shivaji maharaj" in interests  # a phrase two viewers used
    filler = {"bhai", "kab", "aayega", "thoda", "tha", "please", "make", "part", "banao"}
    assert not any(set(term.split()) & filler for term in interests)
    assert "audio thoda" not in interests and "low tha" not in interests

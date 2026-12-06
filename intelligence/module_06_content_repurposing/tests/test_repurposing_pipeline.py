from __future__ import annotations

from intelligence.module_06_content_repurposing.caption_styles import to_ass
from intelligence.module_06_content_repurposing.caption_timing import build_cues, to_srt
from intelligence.module_06_content_repurposing.pipeline import plan_clips
from intelligence.module_06_content_repurposing.reframing import crop_width, plan_crop


def _transcript() -> list[dict]:
    lines = [
        "Why do most beginners quit astronomy in a month?",
        "They buy the wrong telescope first.",
        "A cheap tripod shakes and every star turns into a blur.",
        "That's why a good mount matters more than the lens.",
        "And then there is light pollution.",
        "Turns out a dark site doubles what you can see.",
        "So plan one trip outside the city every month.",
        "This is the best tip I can give you.",
    ]
    return [
        {"start_seconds": i * 7.0, "end_seconds": i * 7.0 + 6.5, "text": t}
        for i, t in enumerate(lines)
    ]


def test_plan_clips_non_overlapping_and_sized() -> None:
    clips = plan_clips(_transcript(), niche="astronomy", k=3)["clips"]
    assert clips
    for a, b in zip(clips, clips[1:], strict=False):
        assert a["end_s"] <= b["start_s"]
    for c in clips:
        assert 20 <= c["end_s"] - c["start_s"] <= 60
        assert c["hashtags"][0] == "#Shorts"
        assert c["captions"] and c["crop"]


def test_crop_follows_face_and_clamps() -> None:
    assert crop_width(1920, 1080) == 608
    face = {"t": 0, "x": 1800, "y": 100, "w": 100, "h": 100}
    keys = plan_crop([face], src_w=1920, src_h=1080, start_s=0, end_s=5)
    assert keys[-1]["x"] <= 1920 - 608
    assert keys[-1]["x"] > keys[0]["x"]


def test_captions() -> None:
    words = [
        {"word": w, "start": i * 0.4, "end": i * 0.4 + 0.35}
        for i, w in enumerate("one two three four five.".split())
    ]
    cues = build_cues(words)
    assert [c["text"] for c in cues] == ["one two three", "four five."]
    assert "-->" in to_srt(cues)
    assert "Dialogue:" in to_ass(cues, "karaoke")

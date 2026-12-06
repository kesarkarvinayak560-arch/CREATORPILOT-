from __future__ import annotations

from intelligence.module_01_content_intelligence.pipeline import (
    analyse_script_content,
    analyse_video_content,
)

SCRIPT = (
    "Hey guys, welcome back to the channel. Today we talk about rockets. "
    "Why do rockets explode on the pad? The problem is pressure. But engineers found a fix. "
    "Turns out the answer is a simple valve. Subscribe for more."
)


def test_script_review_has_timestamped_fixes() -> None:
    out = analyse_script_content(SCRIPT, title="Why rockets explode")
    assert out["input"] == "script"
    assert out["hook"]["checks"]["no_greeting_first"] is False
    fixes = out["review"]["fixes"]
    assert fixes and all("at_s" in f and "time" in f for f in fixes)
    assert out["review"]["top_fixes"] == fixes[:3]


def test_video_content_uses_all_signals() -> None:
    summary = {
        "duration_seconds": 60,
        "window_seconds": 5,
        "title": "Rocket valves",
        "audio_rms_windows": [0.2] * 4 + [0.0] * 4 + [0.2] * 4,
        "visual_motion_windows": [0.1] * 12,
        "static_stretch_windows": [[20, 40]],
        "transcript_segments": [
            {"start_seconds": 0, "end_seconds": 4, "text": "Why do rocket valves fail?"},
            {"start_seconds": 30, "end_seconds": 34, "text": "Turns out the answer is heat."},
        ],
    }
    out = analyse_video_content(summary)
    assert out["hook"]["checks"]["open_loop"]
    texts = " ".join(f["text"] for f in out["review"]["fixes"])
    assert "silence" in texts and "visual change" in texts

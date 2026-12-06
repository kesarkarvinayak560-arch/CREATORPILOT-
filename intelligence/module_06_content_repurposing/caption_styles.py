"""Caption style presets rendered as ASS (Advanced SubStation Alpha) for ffmpeg."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

# Colours are ASS &HAABBGGRR.
STYLES: dict[str, dict[str, Any]] = {
    "bold": {
        "font": "Arial Black",
        "size": 84,
        "primary": "&H00FFFFFF",
        "highlight": "&H0000E5FF",
        "outline": 6,
        "box": False,
    },
    "minimal": {
        "font": "Arial",
        "size": 64,
        "primary": "&H00FFFFFF",
        "highlight": "&H00FFFFFF",
        "outline": 2,
        "box": False,
    },
    "karaoke": {
        "font": "Arial Black",
        "size": 80,
        "primary": "&H00FFFFFF",
        "highlight": "&H0055FF55",
        "outline": 5,
        "box": False,
    },
    "boxed": {
        "font": "Arial",
        "size": 68,
        "primary": "&H00000000",
        "highlight": "&H00000000",
        "outline": 0,
        "box": True,
    },
}

_FORMAT_STYLE = (
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
    "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
    "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"
)
_FORMAT_EVENT = "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"


def _ts(t: float) -> str:
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _karaoke(words: Sequence[dict[str, Any]]) -> str:
    # \k durations are in centiseconds: each word lights up as it is spoken.
    parts = []
    for w in words:
        cs = max(1, int(round((w["end"] - w["start"]) * 100)))
        parts.append("{\\k" + str(cs) + "}" + w["word"])
    return " ".join(parts)


def to_ass(
    cues: Sequence[dict[str, Any]], style: str = "bold", *, width: int = 1080, height: int = 1920
) -> str:
    st = STYLES.get(style, STYLES["bold"])
    border = 3 if st["box"] else 1
    back = "&H80FFFFFF" if st["box"] else "&H64000000"
    style_line = (
        f"Style: Default,{st['font']},{st['size']},{st['primary']},{st['highlight']},"
        f"&H00000000,{back},-1,0,0,0,100,100,0,0,{border},{st['outline']},0,2,60,60,"
        f"{int(height * 0.22)},1"
    )
    header = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "",
        "[V4+ Styles]",
        _FORMAT_STYLE,
        style_line,
        "",
        "[Events]",
        _FORMAT_EVENT,
    ]
    lines = []
    for cue in cues:
        if style == "karaoke" and cue.get("words"):
            text = _karaoke(cue["words"])
        else:
            text = cue["text"].upper() if style == "bold" else cue["text"]
        lines.append(f"Dialogue: 0,{_ts(cue['start'])},{_ts(cue['end'])},Default,,0,0,0,,{text}")
    return "\n".join(header + lines) + "\n"

"""Reframe 16:9 footage to 9:16 by following the speaker's face.

Face boxes come from M1 (``[{t, x, y, w, h}]`` in source pixels). The crop
centre is smoothed so the frame does not jitter, and clamped to the frame.
Without faces the crop stays centred.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


def crop_width(src_w: int, src_h: int, aspect: tuple[int, int] = (9, 16)) -> int:
    return min(src_w, int(round(src_h * aspect[0] / aspect[1])) // 2 * 2)


def plan_crop(
    faces: Sequence[dict[str, Any]],
    *,
    src_w: int,
    src_h: int,
    start_s: float,
    end_s: float,
    smoothing: float = 0.8,
    step_s: float = 0.5,
) -> list[dict[str, float]]:
    """Keyframes ``[{t, x}]``: left edge of the crop over time (t relative to clip start)."""
    cw = crop_width(src_w, src_h)
    max_x = src_w - cw
    inside = sorted(
        (f for f in faces if start_s <= float(f["t"]) <= end_s), key=lambda f: float(f["t"])
    )
    centre = src_w / 2
    keys = []
    t = start_s
    idx = 0
    while t <= end_s + 1e-6:
        while idx + 1 < len(inside) and float(inside[idx + 1]["t"]) <= t:
            idx += 1
        if inside:
            f = inside[idx]
            target = float(f["x"]) + float(f["w"]) / 2
            centre = smoothing * centre + (1 - smoothing) * target
        x = min(max_x, max(0.0, centre - cw / 2))
        keys.append({"t": round(t - start_s, 3), "x": round(x, 1)})
        t += step_s
    return keys


def ffmpeg_crop_filter(keys: Sequence[dict[str, float]], *, src_w: int, src_h: int) -> str:
    """A crop filter whose x follows the keyframes (piecewise constant)."""
    cw = crop_width(src_w, src_h)
    if not keys:
        return f"crop={cw}:{src_h}:{(src_w - cw) // 2}:0"
    expr = str(int(keys[-1]["x"]))
    for i in range(len(keys) - 2, -1, -1):
        expr = f"if(lt(t\\,{keys[i + 1]['t']})\\,{int(keys[i]['x'])}\\,{expr})"
    if len(expr) > 3000:  # ffmpeg expression limits: use the average position
        expr = str(int(sum(k["x"] for k in keys) / len(keys)))
    return f"crop={cw}:{src_h}:{expr}:0"

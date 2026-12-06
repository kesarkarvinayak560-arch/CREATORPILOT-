"""WCAG contrast ratios, and whether a thumbnail stands out on YouTube's light and dark UI."""

from __future__ import annotations

from typing import Any

RGB = tuple[int, int, int]
YOUTUBE_LIGHT: RGB = (255, 255, 255)
YOUTUBE_DARK: RGB = (15, 15, 15)


def _channel(c: float) -> float:
    c = c / 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb: RGB) -> float:
    r, g, b = rgb
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast_ratio(a: RGB, b: RGB) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def hex_to_rgb(value: str) -> RGB:
    v = value.lstrip("#")
    if len(v) == 3:
        v = "".join(ch * 2 for ch in v)
    return int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)


def text_contrast_check(text_rgb: RGB, background_rgb: RGB) -> dict[str, Any]:
    ratio = contrast_ratio(text_rgb, background_rgb)
    status = "pass" if ratio >= 4.5 else "warn" if ratio >= 3 else "fail"
    return {"ratio": ratio, "status": status, "detail": f"Text contrast {ratio}:1 (aim for 4.5:1)"}


def stands_out(dominant_rgb: RGB) -> dict[str, Any]:
    light = contrast_ratio(dominant_rgb, YOUTUBE_LIGHT)
    dark = contrast_ratio(dominant_rgb, YOUTUBE_DARK)
    if min(light, dark) >= 1.5:
        status, detail = "pass", "Stands out on both themes"
    else:
        theme = "light" if light < dark else "dark"
        status, detail = "warn", f"Blends into the {theme} YouTube theme"
    return {"light_ui": light, "dark_ui": dark, "status": status, "detail": detail}

from __future__ import annotations

from intelligence.module_04_packaging_intelligence.pipeline import analyse_packaging
from intelligence.module_04_packaging_intelligence.platform_fit import platform_fit
from intelligence.module_04_packaging_intelligence.text_contrast import contrast_ratio, hex_to_rgb
from intelligence.module_04_packaging_intelligence.title_analysis import mobile_preview
from intelligence.module_04_packaging_intelligence.variant_generation import generate_variants


def test_variants_cover_angles() -> None:
    angles = {v["angle"] for v in generate_variants("budget telescopes")}
    assert {"curiosity", "number", "question", "contrarian"} <= angles


def test_contrast_ratio_known_values() -> None:
    assert contrast_ratio((0, 0, 0), (255, 255, 255)) == 21.0
    assert hex_to_rgb("#fff") == (255, 255, 255)


def test_mobile_preview_truncates() -> None:
    assert mobile_preview("word " * 30).endswith("…")


def test_packaging_report() -> None:
    out = analyse_packaging("budget telescopes", keywords=["telescope"], k=5)
    assert 1 <= len(out["titles"]) <= 5
    assert set(out["platform_fit"]) == {"youtube", "youtube_shorts", "instagram", "tiktok"}
    assert platform_fit("x" * 120)["youtube"]["score"] < 100

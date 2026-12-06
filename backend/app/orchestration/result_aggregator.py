"""Merge content, retention and score output into one ``AnalysisResult`` shape."""

from __future__ import annotations

from typing import Any


def aggregate(
    *,
    content: dict[str, Any],
    retention: dict[str, Any] | None,
    score: dict[str, Any] | None,
    top_k: int = 3,
) -> dict[str, Any]:
    review = content.get("review", {})
    strengths = list(review.get("strengths", []))
    if score:
        seen = {round(float(s.get("at_s", 0))) for s in strengths}
        for s in score.get("strengths", []):
            if round(float(s.get("at_s", 0))) not in seen:
                strengths.append({"at_s": s.get("at_s", 0), "text": s.get("text", "")})
    fixes = [{"at_s": f["at_s"], "text": f["text"]} for f in review.get("fixes", [])]
    if retention:
        for p in retention.get("risk_points", [])[:5]:
            text = f"{p['reason']} {p.get('fix') or ''}".strip()
            if not any(abs(float(f["at_s"]) - float(p["start_s"])) <= 5 for f in fixes):
                fixes.append(
                    {
                        "at_s": round(float(p["start_s"]), 1),
                        "text": text,
                        "severity": p.get("severity", 0.5),
                    }
                )
    # Severity first, then earlier moments (early problems lose more viewers).
    fixes.sort(key=lambda f: (-float(f.get("severity", 0.5)), float(f["at_s"])))
    for i, f in enumerate(fixes, start=1):
        f["priority"] = i
        f.pop("severity", None)
    if score:
        overall, breakdown = int(score["overall"]), score["breakdown"]
    else:
        hook = int(content.get("hook", {}).get("score", 50))
        overall = hook
        breakdown = [
            {"key": "hook", "label": "Hook", "score": hook, "note": "score engine unavailable"}
        ]
    return {
        "overall_score": overall,
        "duration_s": float(content.get("duration_s", 0.0)),
        "breakdown": breakdown,
        "strengths": sorted(strengths, key=lambda s: float(s.get("at_s", 0))),
        "fixes": fixes,
        "top_fixes": fixes[:top_k],
        "dropoff": (retention or {}).get("dropoff", []),
        "label": (retention or {}).get("label", "predicted"),
        "score_label": "potential, not a prediction of views",
    }

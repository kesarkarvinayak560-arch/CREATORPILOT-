"""Ranked, explained recommendations from analyses, packaging reports and briefs."""

from __future__ import annotations

from typing import Any

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.core.security import generate_id
from app.db.models import Recommendation
from app.integrations.platform import ensure_repo_packages


def _explain(action: str, reason: str, at_s: float | None) -> str:
    ensure_repo_packages()
    from explanation.explainer import explain_recommendation

    return explain_recommendation({"action": action, "reason": reason, "at_s": at_s})


def from_analysis(result: dict[str, Any]) -> list[dict[str, Any]]:
    fixes = result.get("fixes", [])
    n = len(fixes)
    weakest = min(result.get("breakdown", []) or [{}], key=lambda b: b.get("score", 100))
    recs = []
    for i, fix in enumerate(fixes):
        reason = weakest.get("label", "this moment") + " is the weakest part of the score"
        recs.append(
            {
                "module": "retention" if "leave" in fix["text"].lower() else "content",
                "kind": "fix",
                "text": fix["text"],
                "why": _explain(fix["text"], reason, fix.get("at_s")),
                "priority": round(1 - i / (n + 1), 3),
                "at_s": fix.get("at_s"),
            }
        )
    return recs


def from_packaging(report: dict[str, Any]) -> list[dict[str, Any]]:
    recs = []
    titles = report.get("titles", [])
    if titles:
        best = titles[0]
        recs.append(
            {
                "module": "packaging",
                "kind": "title",
                "text": f"Use: {best['text']}",
                "why": f"Highest title score ({best['score']}) with a {best['angle']} angle.",
                "priority": 0.8,
                "at_s": None,
            }
        )
    for note in report.get("alignment", {}).get("notes", []):
        recs.append(
            {
                "module": "packaging",
                "kind": "alignment",
                "text": note,
                "why": "Title and thumbnail should work together.",
                "priority": 0.6,
                "at_s": None,
            }
        )
    return recs


def from_ideas(ideas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "module": "creator_radar",
            "kind": "idea",
            "text": i["title"],
            "why": "; ".join(i.get("reasons", [])[:3]) or i.get("why", ""),
            "priority": round(min(1.0, i.get("score", 50) / 100), 3),
            "at_s": None,
        }
        for i in ideas
    ]


def persist(
    db: Session,
    user_id: str,
    recs: list[dict[str, Any]],
    *,
    video_id: str | None = None,
    module: str | None = None,
) -> list[Recommendation]:
    """Replace open recommendations of the same scope, then store the new ones."""
    stmt = delete(Recommendation).where(
        Recommendation.user_id == user_id, Recommendation.status == "open"
    )
    if video_id is not None:
        stmt = stmt.where(Recommendation.video_id == video_id)
    if module is not None:
        stmt = stmt.where(Recommendation.module == module)
    db.execute(stmt)
    rows = [
        Recommendation(
            id=generate_id("rec"),
            user_id=user_id,
            video_id=video_id,
            module=r["module"],
            kind=r["kind"],
            text=r["text"],
            why=r["why"],
            priority=r["priority"],
            at_s=r.get("at_s"),
        )
        for r in recs
    ]
    db.add_all(rows)
    db.commit()
    return rows

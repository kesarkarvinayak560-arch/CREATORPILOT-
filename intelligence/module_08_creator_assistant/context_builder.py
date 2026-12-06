"""Turn the creator's data into retrievable documents and a compact context block."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_08_creator_assistant.retrieval import Document


def documents_from(
    *,
    profile: dict[str, Any] | None = None,
    ideas: Sequence[dict[str, Any]] = (),
    news: Sequence[dict[str, Any]] = (),
    videos: Sequence[dict[str, Any]] = (),
    analyses: Sequence[dict[str, Any]] = (),
) -> list[Document]:
    docs: list[Document] = []
    if profile:
        text = (
            f"Creator {profile.get('name', '')} niche {profile.get('niche', '')} "
            f"language {profile.get('language', '')} goal {profile.get('goal', '')}"
        )
        docs.append(Document("profile", text, "Your profile"))
    for i, idea in enumerate(ideas):
        text = f"Idea: {idea.get('title', '')}. {idea.get('why', '')}"
        docs.append(Document(f"idea:{idea.get('id', i)}", text, "Today's ideas"))
    for i, n in enumerate(news):
        text = f"News: {n.get('title', '')}. {n.get('summary', '')}"
        docs.append(Document(f"news:{i}", text, n.get("source", "News"), n.get("url")))
    for i, v in enumerate(videos):
        text = f"Your video: {v.get('title', '')} with {v.get('views', 0)} views"
        docs.append(Document(f"video:{v.get('id', i)}", text, "Your videos"))
    for i, a in enumerate(analyses):
        fixes = "; ".join(f.get("text", "") for f in a.get("fixes", [])[:3])
        text = f"Video review score {a.get('overall_score')}: {fixes}"
        docs.append(Document(f"analysis:{a.get('job_id', i)}", text, "Video review"))
    return docs


def context_block(profile: dict[str, Any] | None, hits: Sequence[tuple[Document, float]]) -> str:
    lines = []
    if profile:
        lines.append(
            f"Creator niche: {profile.get('niche')}; language: {profile.get('language')}; "
            f"goal: {profile.get('goal')}"
        )
    for i, (doc, _score) in enumerate(hits, start=1):
        lines.append(f"[{i}] ({doc.label}) {doc.text}")
    return "\n".join(lines)

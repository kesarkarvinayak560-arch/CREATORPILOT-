"""Creator Assistant: answers grounded in the creator's own data, with citations.

Retrieval (BM25) finds the relevant briefs, ideas, news and reviews; the LLM
gateway writes the answer. Without a model the assistant still answers with
the retrieved facts, so it degrades instead of failing.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_08_creator_assistant.context_builder import context_block
from intelligence.module_08_creator_assistant.retrieval import Document, Index
from pydantic import BaseModel, Field


class AssistantReply(BaseModel):
    answer: str = Field(min_length=1)
    cited: list[int] = Field(default_factory=list)
    follow_ups: list[str] = Field(default_factory=list)


class AssistantService:
    def __init__(self, llm_client: Any | None = None) -> None:
        self.llm = llm_client

    def answer(
        self,
        question: str,
        documents: Sequence[Document],
        *,
        profile: dict[str, Any] | None = None,
        history: Sequence[dict[str, str]] = (),
    ) -> dict[str, Any]:
        hits = Index(documents).search(question, k=6)
        matched = bool(hits)
        if not matched:
            # Broad questions ("what should I make today?") share no keywords with the
            # data, so fall back to the newest ideas and reviews instead of saying "no data".
            hits = [(doc, 0.0) for doc in documents if doc.id != "profile"][:6]
        context = context_block(profile, hits)

        def fallback() -> AssistantReply:
            if not hits:
                return AssistantReply(
                    answer="I could not find anything about that in your data yet. "
                    "Connect your channel or run a video review first.",
                    follow_ups=["What should I make today?"],
                )
            lines = [f"- {doc.text} [{i}]" for i, (doc, _s) in enumerate(hits[:3], start=1)]
            intro = (
                "Here is what your data says:"
                if matched
                else "I couldn't match that to your data exactly. Here is your latest:"
            )
            return AssistantReply(
                answer=intro + "\n" + "\n".join(lines),
                cited=list(range(1, min(3, len(hits)) + 1)),
            )

        if self.llm is None:
            reply, source = fallback(), "fallback"
        else:
            convo = "\n".join(f"{m['role']}: {m['content']}" for m in list(history)[-6:])
            result = self.llm.generate_json(
                "assistant_answer",
                {
                    "question": question,
                    "context": context or "(no data)",
                    "history": convo or "(none)",
                },
                schema=AssistantReply,
                fallback=fallback,
            )
            reply, source = result.value, result.source
        citations = [
            {"label": hits[i - 1][0].label, "url": hits[i - 1][0].url, "id": hits[i - 1][0].id}
            for i in reply.cited
            if 0 < i <= len(hits)
        ]
        return {
            "answer": reply.answer,
            "citations": citations,
            "follow_ups": reply.follow_ups,
            "source": source,
        }

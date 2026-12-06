"""Creator Assistant chat grounded in the creator's own data."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from sqlalchemy import select

from app.api.dependencies import DB, AppSettings, CurrentUser, rate_limited
from app.core.security import generate_id
from app.db.base import utc_now
from app.db.models import AssistantConversation, AssistantMessage, IdeaRecord, ProcessingJob
from app.llm import get_llm_client
from app.orchestration.module_registry import load
from app.repositories import Repository
from app.schemas import AssistantAskRequest
from app.services.account_service import AccountService

router = APIRouter(prefix="/assistant", tags=["assistant"])


def _messages(db: DB, conversation_id: str) -> list[dict[str, Any]]:
    rows = db.scalars(
        select(AssistantMessage)
        .where(AssistantMessage.conversation_id == conversation_id)
        .order_by(AssistantMessage.created_at)
    )
    return [
        {
            "id": m.id,
            "role": m.role,
            "content": m.content,
            "citations": m.citations,
            "created_at": m.created_at,
        }
        for m in rows
    ]


@router.get("/conversations")
def list_conversations(user: CurrentUser, db: DB) -> list[dict[str, Any]]:
    rows = Repository(db, AssistantConversation).list_owned(user.id, limit=50)
    return [{"id": c.id, "title": c.title, "updated_at": c.updated_at} for c in rows]


@router.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: str, user: CurrentUser, db: DB) -> dict[str, Any]:
    conv = Repository(db, AssistantConversation, label="Conversation").get_owned(
        conversation_id, user.id
    )
    return {"id": conv.id, "title": conv.title, "messages": _messages(db, conv.id)}


@router.post("/ask", dependencies=[rate_limited("assistant")])
def ask(
    payload: AssistantAskRequest, user: CurrentUser, db: DB, settings: AppSettings
) -> dict[str, Any]:
    repo = Repository(db, AssistantConversation, label="Conversation")
    if payload.conversation_id:
        conv = repo.get_owned(payload.conversation_id, user.id)
    else:
        conv = repo.add(
            AssistantConversation(
                id=generate_id("cnv"), user_id=user.id, title=payload.question[:80]
            )
        )
    history = [{"role": m["role"], "content": m["content"]} for m in _messages(db, conv.id)]
    prefs = AccountService(db, settings).get_or_create_preferences(user)
    profile = {
        "name": user.name,
        "niche": prefs.niche,
        "language": prefs.language,
        "goal": prefs.goal,
    }
    ideas = db.scalars(
        select(IdeaRecord)
        .where(IdeaRecord.user_id == user.id)
        .order_by(IdeaRecord.created_at.desc())
        .limit(10)
    ).all()
    jobs = db.scalars(
        select(ProcessingJob)
        .where(ProcessingJob.user_id == user.id, ProcessingJob.status == "done")
        .order_by(ProcessingJob.created_at.desc())
        .limit(5)
    ).all()
    from intelligence.module_08_creator_assistant.context_builder import documents_from

    docs = documents_from(
        profile=profile,
        ideas=[{"id": i.id, "title": i.title, "why": i.why} for i in ideas],
        analyses=[
            {"job_id": j.id, **(j.result_json or {})} for j in jobs if j.kind != "repurposing"
        ],
    )
    service = load("assistant")(get_llm_client())
    reply = service.answer(payload.question, docs, profile=profile, history=history)
    now = utc_now()
    db.add(
        AssistantMessage(
            id=generate_id("msg"),
            conversation_id=conv.id,
            role="user",
            content=payload.question,
            created_at=now,
        )
    )
    db.add(
        AssistantMessage(
            id=generate_id("msg"),
            conversation_id=conv.id,
            role="assistant",
            content=reply["answer"],
            citations=reply["citations"],
        )
    )
    conv.updated_at = now
    db.commit()
    return {"conversation_id": conv.id, **reply}

"""Title variants, hooks, packaging report and thumbnail check."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.dependencies import CurrentUser, get_media_service, rate_limited
from app.integrations.platform import ensure_repo_packages
from app.llm import get_llm_client
from app.orchestration.module_registry import load
from app.schemas import HooksRequest, PackagingRequest, ThumbnailCheckSchema, TitlesRequest
from app.services.media_service import MediaService

router = APIRouter(tags=["packaging"], dependencies=[rate_limited("generation")])


@router.post("/thumbnails/check", response_model=ThumbnailCheckSchema)
async def check_thumbnail(
    user: CurrentUser,
    media: Annotated[MediaService, Depends(get_media_service)],
    image: Annotated[UploadFile | None, File()] = None,
    title: Annotated[str | None, Form()] = None,
) -> ThumbnailCheckSchema:
    """Audit a thumbnail image for mobile legibility, focus, contrast, face, and safe zones."""
    result = await media.check_thumbnail(user, image=image, title=title)
    return ThumbnailCheckSchema.model_validate(result)


@router.post("/packaging/titles")
def title_variants(payload: TitlesRequest, user: CurrentUser) -> dict[str, Any]:
    """10-20 titles with different angles, scored. A quality check, not a CTR forecast."""
    ensure_repo_packages()
    from generation.title_generator import generate_titles

    return generate_titles(
        payload.topic,
        niche=payload.niche,
        keywords=payload.keywords,
        script_excerpt=payload.script_excerpt,
        k=payload.k,
        client=get_llm_client(),
    )


@router.post("/packaging/hooks")
def hooks(payload: HooksRequest, user: CurrentUser) -> dict[str, Any]:
    ensure_repo_packages()
    from generation.hook_generator import generate_hooks

    return generate_hooks(payload.topic, niche=payload.niche, client=get_llm_client())


@router.post("/packaging/report")
def packaging_report(payload: PackagingRequest, user: CurrentUser) -> dict[str, Any]:
    """Rank titles, check title/thumbnail alignment and per-platform fit."""
    return load("packaging")(
        payload.topic,
        titles=payload.titles,
        keywords=payload.keywords,
        thumbnail_text=payload.thumbnail_text,
        description=payload.description,
        hashtags=payload.hashtags,
    )

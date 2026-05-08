# backend/routes/posts.py
import uuid
import json
import asyncio
from datetime import datetime, timezone
from typing import AsyncGenerator, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.database import get_db
from backend.models import TiktokPost, ResearchBrief, Slide, PostStatus
from backend.schemas import (
    CreatePostRequest, UpdateResearchRequest, ScheduleRequest,
    PostOut, ResearchBriefOut, SlideOut,
)
from backend.services import gemini
from backend.services.notebooklm_svc import generate_slide_images, format_slides_as_gamma_text

router = APIRouter()

# In-memory SSE progress store: { post_id_str: { step, progress, done } }
_progress: dict[str, dict] = {}


# ── Helpers ────────────────────────────────────────────────────────────────

def _post_out(post: TiktokPost, slide_count: int = 0) -> PostOut:
    return PostOut(
        id=post.id,
        topic=post.topic,
        target_audience=post.target_audience,
        title=post.title,
        caption=post.caption,
        hashtags=post.hashtags,
        hook_text=post.hook_text,
        status=post.status,
        scheduled_at=post.scheduled_at,
        posted_at=post.posted_at,
        created_at=post.created_at,
        slide_count=slide_count,
    )


async def _get_post_or_404(post_id: uuid.UUID, db: AsyncSession) -> TiktokPost:
    result = await db.execute(select(TiktokPost).where(TiktokPost.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


# ── CRUD ───────────────────────────────────────────────────────────────────

@router.post("/posts", response_model=PostOut, status_code=201)
async def create_post(body: CreatePostRequest, db: AsyncSession = Depends(get_db)):
    post = TiktokPost(topic=body.topic, target_audience=body.target_audience)
    db.add(post)
    await db.commit()
    await db.refresh(post)
    return _post_out(post)


@router.get("/posts", response_model=list[PostOut])
async def list_posts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TiktokPost)
        .options(selectinload(TiktokPost.slides))
        .order_by(TiktokPost.created_at.desc())
    )
    return [_post_out(p, len(p.slides)) for p in result.scalars().all()]


@router.get("/posts/{post_id}", response_model=PostOut)
async def get_post(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TiktokPost)
        .options(selectinload(TiktokPost.slides))
        .where(TiktokPost.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return _post_out(post, len(post.slides))


# ── Research Pipeline ──────────────────────────────────────────────────────

@router.post("/posts/{post_id}/research", response_model=ResearchBriefOut)
async def generate_research(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    post = await _get_post_or_404(post_id, db)
    post.status = PostStatus.researching
    await db.commit()

    try:
        brief_data = await gemini.generate_research_brief(post.topic, post.target_audience)
    except Exception as e:
        post.status = PostStatus.draft
        await db.commit()
        raise HTTPException(status_code=502, detail=str(e))

    # Upsert research brief
    existing = await db.execute(select(ResearchBrief).where(ResearchBrief.post_id == post_id))
    brief = existing.scalar_one_or_none()
    if brief:
        brief.context_pain = brief_data["context_pain"]
        brief.solution = brief_data["solution"]
        brief.data_evidence = brief_data["data_evidence"]
        brief.call_to_action = brief_data["call_to_action"]
    else:
        brief = ResearchBrief(post_id=post_id, **brief_data)
        db.add(brief)

    post.status = PostStatus.draft
    await db.commit()
    await db.refresh(brief)
    return ResearchBriefOut.model_validate(brief)


@router.patch("/posts/{post_id}/research", response_model=ResearchBriefOut)
async def update_research(
    post_id: uuid.UUID, body: UpdateResearchRequest, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ResearchBrief).where(ResearchBrief.post_id == post_id))
    brief = result.scalar_one_or_none()
    if not brief:
        raise HTTPException(status_code=404, detail="Research brief not found")
    brief.context_pain = body.context_pain
    brief.solution = body.solution
    brief.data_evidence = body.data_evidence
    brief.call_to_action = body.call_to_action
    await db.commit()
    await db.refresh(brief)
    return ResearchBriefOut.model_validate(brief)


@router.post("/posts/{post_id}/research/approve", status_code=204)
async def approve_research(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    post = await _get_post_or_404(post_id, db)
    post.status = PostStatus.scripting
    await db.commit()


# ── Script Pipeline ────────────────────────────────────────────────────────

@router.post("/posts/{post_id}/script")
async def generate_script(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TiktokPost)
        .options(selectinload(TiktokPost.research_brief))
        .where(TiktokPost.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if not post.research_brief:
        raise HTTPException(status_code=400, detail="Research brief required first")

    brief_dict = {
        "context_pain": post.research_brief.context_pain,
        "solution": post.research_brief.solution,
        "data_evidence": post.research_brief.data_evidence,
        "call_to_action": post.research_brief.call_to_action,
    }

    try:
        script_data = await gemini.generate_script_and_metadata(
            post.topic, post.target_audience, brief_dict
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    post.title = script_data["title"]
    post.caption = script_data["caption"]
    post.hashtags = script_data["hashtags"]
    post.hook_text = script_data["hook_text"]

    # Replace existing slides
    existing_slides = await db.execute(select(Slide).where(Slide.post_id == post_id))
    for s in existing_slides.scalars().all():
        await db.delete(s)

    for slide_data in script_data["slides"]:
        db.add(Slide(
            post_id=post_id,
            slide_number=slide_data["slide_number"],
            slide_title=slide_data["slide_title"],
            slide_bullets=slide_data["slide_bullets"],
            visual_prompt=slide_data["visual_prompt"],
        ))

    await db.commit()
    return script_data


@router.post("/posts/{post_id}/script/approve", status_code=204)
async def approve_script(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    post = await _get_post_or_404(post_id, db)
    post.status = PostStatus.generating
    await db.commit()


# ── Generate Images + SSE ──────────────────────────────────────────────────

async def _run_generation(post_id: str, slides: list[dict]) -> None:
    """Background task: NotebookLM → PDF → PNG → DB."""
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from backend.config import settings

    engine = create_async_engine(settings.database_url)
    Session = async_sessionmaker(engine, expire_on_commit=False)

    async def progress_cb(step: str, progress: int) -> None:
        _progress[post_id] = {"step": step, "progress": progress, "done": False}

    script_text = format_slides_as_gamma_text(slides)

    try:
        images = await generate_slide_images(script_text, progress_cb)

        async with Session() as db:
            await progress_cb("saving_to_database", 95)

            for i, img_bytes in enumerate(images):
                res = await db.execute(
                    select(Slide).where(
                        Slide.post_id == uuid.UUID(post_id),
                        Slide.slide_number == i + 1,
                    )
                )
                slide = res.scalar_one_or_none()
                if slide:
                    slide.image_data = img_bytes
                else:
                    db.add(Slide(
                        post_id=uuid.UUID(post_id),
                        slide_number=i + 1,
                        image_data=img_bytes,
                    ))

            res = await db.execute(
                select(TiktokPost).where(TiktokPost.id == uuid.UUID(post_id))
            )
            post = res.scalar_one_or_none()
            if post:
                post.status = PostStatus.ready

            await db.commit()

        _progress[post_id] = {"step": "completed", "progress": 100, "done": True}

    except Exception as e:
        _progress[post_id] = {"step": f"error: {e}", "progress": -1, "done": True}
    finally:
        await engine.dispose()


@router.post("/posts/{post_id}/generate", status_code=202)
async def generate_images(
    post_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TiktokPost)
        .options(selectinload(TiktokPost.slides))
        .where(TiktokPost.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    slides_data = [
        {
            "slide_number": s.slide_number,
            "slide_title": s.slide_title,
            "slide_bullets": s.slide_bullets,
            "visual_prompt": s.visual_prompt,
        }
        for s in post.slides
    ]

    post_id_str = str(post_id)
    _progress[post_id_str] = {"step": "starting", "progress": 0, "done": False}
    background_tasks.add_task(_run_generation, post_id_str, slides_data)
    return {"message": "Generation started"}


@router.get("/posts/{post_id}/status")
async def stream_status(post_id: uuid.UUID):
    post_id_str = str(post_id)

    async def event_stream() -> AsyncGenerator[str, None]:
        while True:
            state = _progress.get(
                post_id_str, {"step": "waiting", "progress": 0, "done": False}
            )
            yield f"data: {json.dumps(state)}\n\n"
            if state.get("done"):
                break
            await asyncio.sleep(1)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ── Slides ─────────────────────────────────────────────────────────────────

@router.get("/posts/{post_id}/slides", response_model=list[SlideOut])
async def list_slides(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Slide)
        .where(Slide.post_id == post_id)
        .order_by(Slide.slide_number)
    )
    return [SlideOut.from_slide(s) for s in result.scalars().all()]


@router.get("/posts/{post_id}/slides/{slide_number}/image")
async def get_slide_image(
    post_id: uuid.UUID, slide_number: int, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Slide).where(
            Slide.post_id == post_id, Slide.slide_number == slide_number
        )
    )
    slide = result.scalar_one_or_none()
    if not slide or not slide.image_data:
        raise HTTPException(status_code=404, detail="Image not found")
    return Response(content=slide.image_data, media_type="image/png")


# ── Schedule & Mark Posted ─────────────────────────────────────────────────

@router.patch("/posts/{post_id}/schedule", status_code=204)
async def schedule_post(
    post_id: uuid.UUID, body: ScheduleRequest, db: AsyncSession = Depends(get_db)
):
    post = await _get_post_or_404(post_id, db)
    post.scheduled_at = body.scheduled_at
    post.status = PostStatus.scheduled
    await db.commit()


@router.patch("/posts/{post_id}/mark-posted", status_code=204)
async def mark_posted(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    post = await _get_post_or_404(post_id, db)
    post.posted_at = datetime.now(timezone.utc)
    post.status = PostStatus.posted
    await db.commit()

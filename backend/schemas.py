# backend/schemas.py
import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


# --- Request schemas ---

class CreatePostRequest(BaseModel):
    topic: str
    target_audience: str = ""


class UpdateResearchRequest(BaseModel):
    context_pain: str
    solution: str
    data_evidence: str
    call_to_action: str


class ScheduleRequest(BaseModel):
    scheduled_at: datetime


# --- Response schemas ---

class ResearchBriefOut(BaseModel):
    id: uuid.UUID
    post_id: uuid.UUID
    context_pain: str
    solution: str
    data_evidence: str
    call_to_action: str

    model_config = {"from_attributes": True}


class SlideOut(BaseModel):
    id: uuid.UUID
    post_id: uuid.UUID
    slide_number: int
    slide_title: str
    slide_bullets: list[str]
    visual_prompt: str
    has_image: bool

    model_config = {"from_attributes": True}

    @classmethod
    def from_slide(cls, slide) -> "SlideOut":
        return cls(
            id=slide.id,
            post_id=slide.post_id,
            slide_number=slide.slide_number,
            slide_title=slide.slide_title,
            slide_bullets=slide.slide_bullets or [],
            visual_prompt=slide.visual_prompt,
            has_image=slide.image_data is not None,
        )


class PostOut(BaseModel):
    id: uuid.UUID
    topic: str
    target_audience: str
    title: Optional[str] = None
    caption: Optional[str] = None
    hashtags: Optional[list[str]] = None
    hook_text: Optional[str] = None
    status: str
    scheduled_at: Optional[datetime] = None
    posted_at: Optional[datetime] = None
    created_at: datetime
    slide_count: int = 0

    model_config = {"from_attributes": True}

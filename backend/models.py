import uuid
import enum
from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Text, Integer, Enum, TIMESTAMP, ForeignKey, LargeBinary
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database import Base

class PostStatus(str, enum.Enum):
    draft = "draft"
    researching = "researching"
    scripting = "scripting"
    generating = "generating"
    ready = "ready"
    scheduled = "scheduled"
    posted = "posted"

class TiktokPost(Base):
    __tablename__ = "tiktok_posts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic: Mapped[str] = mapped_column(Text, nullable=False)
    target_audience: Mapped[str] = mapped_column(Text, default="")
    title: Mapped[Optional[str]] = mapped_column(Text)
    caption: Mapped[Optional[str]] = mapped_column(Text)
    hashtags: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String))
    hook_text: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[PostStatus] = mapped_column(Enum(PostStatus), default=PostStatus.draft)
    scheduled_at: Mapped[Optional[datetime]] = mapped_column(TIMESTAMP(timezone=True))
    posted_at: Mapped[Optional[datetime]] = mapped_column(TIMESTAMP(timezone=True))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    research_brief: Mapped[Optional["ResearchBrief"]] = relationship(back_populates="post", uselist=False)
    slides: Mapped[List["Slide"]] = relationship(back_populates="post", order_by="Slide.slide_number")

class ResearchBrief(Base):
    __tablename__ = "research_briefs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    post_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tiktok_posts.id"), unique=True)
    context_pain: Mapped[str] = mapped_column(Text, default="")
    solution: Mapped[str] = mapped_column(Text, default="")
    data_evidence: Mapped[str] = mapped_column(Text, default="")
    call_to_action: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    post: Mapped["TiktokPost"] = relationship(back_populates="research_brief")

class Slide(Base):
    __tablename__ = "slides"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    post_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tiktok_posts.id"))
    slide_number: Mapped[int] = mapped_column(Integer)
    slide_title: Mapped[str] = mapped_column(Text, default="")
    slide_bullets: Mapped[list] = mapped_column(JSONB, default=list)
    visual_prompt: Mapped[str] = mapped_column(Text, default="")
    image_data: Mapped[Optional[bytes]] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    post: Mapped["TiktokPost"] = relationship(back_populates="slides")

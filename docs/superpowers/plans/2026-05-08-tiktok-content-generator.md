# TikTok Content Generator — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Web app nhận topic → Gemini research + script theo skill-script.md → NotebookLM tạo slide PDF → chuyển PNG → lưu PostgreSQL → hiển thị gallery quản lý TikTok content.

**Architecture:** FastAPI backend xử lý pipeline AI (Gemini → NotebookLM → pymupdf). React frontend wizard 3 bước có approval gate. SSE stream progress real-time khi NotebookLM generate.

**Tech Stack:** Python 3.14, FastAPI, SQLAlchemy 2.x (async), Alembic, asyncpg, PostgreSQL, google-generativeai, notebooklm-py, pymupdf, React 18, Vite, React Router v6, Axios

---

## File Map

```
d:\notebooklm code\
├── backend\
│   ├── main.py                  # FastAPI app + CORS + router mount
│   ├── config.py                # Settings từ .env
│   ├── database.py              # Async engine + SessionLocal
│   ├── models.py                # SQLAlchemy ORM models
│   ├── schemas.py               # Pydantic request/response schemas
│   ├── routes\
│   │   ├── __init__.py
│   │   └── posts.py             # Tất cả /api/posts endpoints
│   └── services\
│       ├── __init__.py
│       ├── gemini.py            # Gemini API: research + script (JSON mode)
│       └── notebooklm_svc.py   # notebooklm-py: slide-deck + PDF→PNG
├── frontend\
│   ├── package.json
│   ├── index.html
│   └── src\
│       ├── main.jsx
│       ├── App.jsx              # Router + routes
│       ├── api.js               # Axios client
│       ├── pages\
│       │   ├── Home.jsx         # Danh sách posts + Create modal
│       │   └── Post.jsx         # Wizard container (3 steps)
│       └── components\
│           ├── ResearchBrief.jsx  # Step 1 UI
│           ├── ScriptEditor.jsx   # Step 2 UI
│           ├── ProgressBar.jsx    # Step 3 SSE UI
│           └── SlideGallery.jsx   # Gallery + schedule UI
├── .env
├── alembic.ini
├── alembic\
│   ├── env.py
│   └── versions\
│       └── 001_initial.py
└── skill-script.md
```

---

## Task 1: Project Structure & Dependencies

**Files:**
- Create: `backend\requirements.txt`
- Create: `backend\__init__.py` (empty)
- Create: `backend\services\__init__.py` (empty)
- Create: `backend\routes\__init__.py` (empty)

- [ ] **Step 1: Tạo thư mục backend**

```powershell
cd "d:\notebooklm code"
mkdir backend, backend\routes, backend\services
New-Item backend\__init__.py, backend\routes\__init__.py, backend\services\__init__.py -ItemType File
```

- [ ] **Step 2: Tạo requirements.txt**

```
# d:\notebooklm code\backend\requirements.txt
fastapi==0.115.5
uvicorn[standard]==0.32.1
sqlalchemy[asyncio]==2.0.36
asyncpg==0.30.0
alembic==1.14.0
google-generativeai==0.8.3
pymupdf==1.25.3
python-dotenv==1.0.1
python-multipart==0.0.12
pydantic-settings==2.6.1
```

- [ ] **Step 3: Cài Python dependencies**

```powershell
cd "d:\notebooklm code\backend"
py -m pip install -r requirements.txt
```

Expected output: `Successfully installed fastapi-0.115.5 ...`

- [ ] **Step 4: Tạo frontend với Vite**

```powershell
cd "d:\notebooklm code"
npm create vite@latest frontend -- --template react
cd frontend
npm install
npm install axios react-router-dom
```

- [ ] **Step 5: Verify Vite chạy được**

```powershell
cd "d:\notebooklm code\frontend"
npm run dev
```

Expected: `Local: http://localhost:5173/` — Ctrl+C để dừng.

- [ ] **Step 6: Commit**

```powershell
cd "d:\notebooklm code"
git init
git add backend\requirements.txt frontend\package.json
git commit -m "chore: init project structure"
```

---

## Task 2: Environment & Database Setup

**Files:**
- Create: `.env`
- Create: `backend\config.py`
- Create: `backend\database.py`
- Create: `backend\models.py`
- Create: `alembic.ini` + `alembic\env.py` + `alembic\versions\001_initial.py`

- [ ] **Step 1: Tạo file .env**

```
# d:\notebooklm code\.env
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/tiktok_content
SKILL_SCRIPT_PATH=d:/notebooklm code/skill-script.md
```

Thay `password` bằng mật khẩu PostgreSQL thực của bạn.

- [ ] **Step 2: Tạo config.py**

```python
# backend/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gemini_api_key: str
    database_url: str
    skill_script_path: str

    class Config:
        env_file = "d:/notebooklm code/.env"

settings = Settings()
```

- [ ] **Step 3: Tạo database.py**

```python
# backend/database.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from backend.config import settings

engine = create_async_engine(settings.database_url, echo=False)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db() -> AsyncSession:
    async with SessionLocal() as session:
        yield session
```

- [ ] **Step 4: Tạo models.py**

```python
# backend/models.py
import uuid
import enum
from datetime import datetime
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
    title: Mapped[str | None] = mapped_column(Text)
    caption: Mapped[str | None] = mapped_column(Text)
    hashtags: Mapped[list[str] | None] = mapped_column(ARRAY(String))
    hook_text: Mapped[str | None] = mapped_column(Text)
    status: Mapped[PostStatus] = mapped_column(Enum(PostStatus), default=PostStatus.draft)
    scheduled_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))
    posted_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    research_brief: Mapped["ResearchBrief | None"] = relationship(back_populates="post", uselist=False)
    slides: Mapped[list["Slide"]] = relationship(back_populates="post", order_by="Slide.slide_number")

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
    image_data: Mapped[bytes | None] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    post: Mapped["TiktokPost"] = relationship(back_populates="slides")
```

- [ ] **Step 5: Tạo PostgreSQL database**

```powershell
# Mở psql và chạy:
psql -U postgres -c "CREATE DATABASE tiktok_content;"
```

- [ ] **Step 6: Setup Alembic**

```powershell
cd "d:\notebooklm code"
py -m alembic init alembic
```

- [ ] **Step 7: Sửa alembic\env.py để dùng models**

Thay toàn bộ nội dung `alembic\env.py` bằng:

```python
# alembic/env.py
import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from backend.database import Base
from backend import models  # noqa: F401 — registers all models
from backend.config import settings

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", settings.database_url)
target_metadata = Base.metadata

def run_migrations_offline():
    context.configure(url=settings.database_url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online():
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
```

- [ ] **Step 8: Tạo initial migration và apply**

```powershell
cd "d:\notebooklm code"
py -m alembic revision --autogenerate -m "initial"
py -m alembic upgrade head
```

Expected: `Running upgrade  -> <hash>, initial`

- [ ] **Step 9: Verify tables đã được tạo**

```powershell
psql -U postgres -d tiktok_content -c "\dt"
```

Expected: `tiktok_posts`, `research_briefs`, `slides` xuất hiện trong danh sách.

- [ ] **Step 10: Commit**

```powershell
cd "d:\notebooklm code"
git add .env.example backend\config.py backend\database.py backend\models.py alembic\
git commit -m "feat: database models and alembic migration"
```

(Thêm `.env` vào `.gitignore`, không commit `.env` thật)

---

## Task 3: Gemini Service — Research Brief

**Files:**
- Create: `backend\services\gemini.py`

- [ ] **Step 1: Tạo gemini.py với Research Brief generator**

```python
# backend/services/gemini.py
import json
import google.generativeai as genai
from backend.config import settings

genai.configure(api_key=settings.gemini_api_key)

def _load_skill_script() -> str:
    with open(settings.skill_script_path, "r", encoding="utf-8") as f:
        return f.read()

def _get_model(json_mode: bool = True):
    config = {"response_mime_type": "application/json"} if json_mode else {}
    return genai.GenerativeModel(
        "gemini-2.0-flash",
        system_instruction=_load_skill_script(),
        generation_config=config,
    )

async def generate_research_brief(topic: str, audience: str) -> dict:
    """
    Trả về dict với keys: context_pain, solution, data_evidence, call_to_action
    """
    model = _get_model(json_mode=True)
    prompt = f"""Chủ đề: {topic}
Đối tượng người nghe: {audience or "người làm chuyên môn trong lĩnh vực"}

Chạy Bước 1 (Research Brief). Trả về JSON với cấu trúc:
{{
  "context_pain": "...",
  "solution": "...",
  "data_evidence": "...",
  "call_to_action": "..."
}}
Mỗi phần phải đầy đủ, chuyên sâu, đúng hướng dẫn trong skill."""

    response = model.generate_content(prompt)
    return json.loads(response.text)
```

- [ ] **Step 2: Test generate_research_brief thủ công**

Tạo file `backend\test_gemini.py` tạm thời:

```python
# backend/test_gemini.py  (xóa sau khi test xong)
import asyncio
import sys, os
sys.path.insert(0, r"d:\notebooklm code")
from backend.services.gemini import generate_research_brief

async def main():
    result = await generate_research_brief(
        "AI sẽ thay thế lập trình viên",
        "lập trình viên Việt Nam"
    )
    print(result.keys())
    print(result["context_pain"][:100])

asyncio.run(main())
```

```powershell
cd "d:\notebooklm code"
py backend\test_gemini.py
```

Expected: In ra `dict_keys(['context_pain', 'solution', 'data_evidence', 'call_to_action'])` và 100 ký tự đầu của phần 1.

- [ ] **Step 3: Xóa file test**

```powershell
Remove-Item "d:\notebooklm code\backend\test_gemini.py"
```

---

## Task 4: Gemini Service — Script & TikTok Metadata

**Files:**
- Modify: `backend\services\gemini.py`

- [ ] **Step 1: Thêm generate_script_and_metadata vào gemini.py**

Append vào cuối `backend\services\gemini.py`:

```python
async def generate_script_and_metadata(
    topic: str,
    audience: str,
    research_brief: dict
) -> dict:
    """
    Trả về dict:
    {
      "title": str,
      "caption": str,
      "hashtags": [str],
      "hook_text": str,
      "slides": [
        {
          "slide_number": int,
          "slide_title": str,       # ≤7 chữ
          "slide_bullets": [str],   # ≤15 chữ mỗi bullet
          "visual_prompt": str
        }
      ]
    }
    """
    model = _get_model(json_mode=True)

    brief_text = f"""Bối cảnh & Nỗi đau: {research_brief['context_pain']}

Giải pháp & Tư duy mới: {research_brief['solution']}

Dữ liệu & Bằng chứng: {research_brief['data_evidence']}

Hành động: {research_brief['call_to_action']}"""

    prompt = f"""Chủ đề: {topic}
Đối tượng: {audience or "người làm chuyên môn trong lĩnh vực"}

Đây là Research Brief đã được duyệt:
{brief_text}

Chạy Bước 2 (Slide Architect). Đồng thời tạo TikTok metadata.

Trả về JSON với cấu trúc:
{{
  "title": "tiêu đề bài TikTok (hooky, dưới 60 ký tự)",
  "caption": "caption TikTok (150-300 ký tự, hấp dẫn)",
  "hashtags": ["#Tag1", "#Tag2", "#Tag3", "#Tag4", "#Tag5"],
  "hook_text": "câu hook 3 giây đầu video (dưới 15 chữ, gây tò mò mạnh)",
  "slides": [
    {{
      "slide_number": 1,
      "slide_title": "TIÊU ĐỀ TỐI ĐA 7 CHỮ",
      "slide_bullets": ["bullet ≤15 chữ dùng power verb", "bullet 2", "bullet 3"],
      "visual_prompt": "Mô tả chi tiết ảnh: phong cách + thành phần + màu sắc + tỉ lệ 16:9"
    }}
  ]
}}

Tạo đúng số slide theo độ phức tạp (7-9 slide). Tuân thủ tất cả quy tắc trong skill."""

    response = model.generate_content(prompt)
    return json.loads(response.text)
```

- [ ] **Step 2: Test generate_script_and_metadata**

```python
# backend/test_script.py (tạm thời)
import asyncio, sys, os
sys.path.insert(0, r"d:\notebooklm code")
from backend.services.gemini import generate_research_brief, generate_script_and_metadata

async def main():
    brief = await generate_research_brief("AI sẽ thay thế lập trình viên", "lập trình viên")
    script = await generate_script_and_metadata("AI sẽ thay thế lập trình viên", "lập trình viên", brief)
    print(f"Title: {script['title']}")
    print(f"Slides: {len(script['slides'])}")
    print(f"Slide 1: {script['slides'][0]['slide_title']}")

asyncio.run(main())
```

```powershell
py backend\test_script.py
```

Expected: In ra title, số lượng slides (7-9), và tiêu đề slide 1.

- [ ] **Step 3: Xóa file test**

```powershell
Remove-Item "d:\notebooklm code\backend\test_script.py"
```

- [ ] **Step 4: Commit**

```powershell
git add backend\services\gemini.py
git commit -m "feat: gemini service for research brief and slide script"
```

---

## Task 5: NotebookLM & PDF-to-Image Service

**Files:**
- Create: `backend\services\notebooklm_svc.py`

- [ ] **Step 1: Tạo notebooklm_svc.py**

```python
# backend/services/notebooklm_svc.py
import os
import uuid
import tempfile
import asyncio
import fitz  # pymupdf
from typing import AsyncGenerator
from notebooklm import NotebookLMClient

async def generate_slide_images(
    slide_script_text: str,
    progress_callback=None
) -> list[bytes]:
    """
    Nhận slide script text → tạo NotebookLM notebook → gen slide-deck PDF
    → chuyển từng trang PDF thành PNG bytes.
    
    progress_callback(step: str, progress: int) gọi để update SSE.
    Trả về list[bytes], mỗi phần tử là PNG bytes của 1 slide.
    """
    tmp_pdf_path = None
    tmp_txt_path = None

    try:
        async with await NotebookLMClient.from_storage() as client:
            # Bước 1: Tạo notebook
            if progress_callback:
                await progress_callback("notebooklm_creating_notebook", 10)
            notebook_title = f"TikTok Script {uuid.uuid4().hex[:8]}"
            nb = await client.notebooks.create(notebook_title)

            # Bước 2: Add slide script làm source (dưới dạng text file)
            if progress_callback:
                await progress_callback("notebooklm_adding_source", 30)
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".txt", delete=False, encoding="utf-8"
            ) as f:
                f.write(slide_script_text)
                tmp_txt_path = f.name
            await client.sources.add_file(nb.id, tmp_txt_path, wait=True)

            # Bước 3: Generate slide-deck
            if progress_callback:
                await progress_callback("notebooklm_generating_slides", 50)
            status = await client.artifacts.generate_slide_deck(nb.id)
            await client.artifacts.wait_for_completion(nb.id, status.task_id)

            if progress_callback:
                await progress_callback("notebooklm_generating_slides", 70)

            # Bước 4: Download PDF
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
                tmp_pdf_path = f.name
            await client.artifacts.download_slide_deck(nb.id, tmp_pdf_path)

            # Bước 5: Xóa notebook (cleanup)
            try:
                await client.notebooks.delete(nb.id)
            except Exception:
                pass

    finally:
        if tmp_txt_path and os.path.exists(tmp_txt_path):
            os.unlink(tmp_txt_path)

    # Bước 6: Chuyển PDF sang PNG với pymupdf
    if progress_callback:
        await progress_callback("converting_pdf_to_images", 80)

    images: list[bytes] = []
    try:
        doc = fitz.open(tmp_pdf_path)
        for page in doc:
            pix = page.get_pixmap(dpi=150)
            images.append(pix.tobytes("png"))
        doc.close()
    finally:
        if tmp_pdf_path and os.path.exists(tmp_pdf_path):
            os.unlink(tmp_pdf_path)

    return images


def format_slides_as_gamma_text(slides: list[dict]) -> str:
    """Chuyển list slides JSON thành plain text format để add vào NotebookLM."""
    lines = []
    for s in slides:
        lines.append(f"SLIDE {s['slide_number']}: {s['slide_title']}")
        lines.append("")
        lines.append("Nội dung:")
        for bullet in s["slide_bullets"]:
            lines.append(f"- {bullet}")
        lines.append("")
        lines.append(f"Visual Prompt: {s['visual_prompt']}")
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)
```

- [ ] **Step 2: Verify pymupdf đã cài**

```powershell
py -c "import fitz; print(fitz.__version__)"
```

Expected: in ra version number, ví dụ `1.25.3`

- [ ] **Step 3: Commit**

```powershell
git add backend\services\notebooklm_svc.py
git commit -m "feat: notebooklm service with PDF to PNG conversion"
```

---

## Task 6: Pydantic Schemas & FastAPI Core

**Files:**
- Create: `backend\schemas.py`
- Create: `backend\main.py`

- [ ] **Step 1: Tạo schemas.py**

```python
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

    class Config:
        from_attributes = True

class SlideOut(BaseModel):
    id: uuid.UUID
    post_id: uuid.UUID
    slide_number: int
    slide_title: str
    slide_bullets: list[str]
    visual_prompt: str
    has_image: bool

    class Config:
        from_attributes = True

    @classmethod
    def from_orm_with_image(cls, slide):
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
    title: Optional[str]
    caption: Optional[str]
    hashtags: Optional[list[str]]
    hook_text: Optional[str]
    status: str
    scheduled_at: Optional[datetime]
    posted_at: Optional[datetime]
    created_at: datetime
    slide_count: int = 0

    class Config:
        from_attributes = True
```

- [ ] **Step 2: Tạo main.py**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.posts import router as posts_router

app = FastAPI(title="TikTok Content Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(posts_router, prefix="/api")

@app.get("/health")
async def health():
    return {"status": "ok"}
```

- [ ] **Step 3: Test FastAPI khởi động**

```powershell
cd "d:\notebooklm code"
py -m uvicorn backend.main:app --reload --port 8000
```

Expected: `Application startup complete.` — Ctrl+C để dừng.

- [ ] **Step 4: Commit**

```powershell
git add backend\schemas.py backend\main.py
git commit -m "feat: pydantic schemas and fastapi core"
```

---

## Task 7: FastAPI Routes — CRUD + Pipeline

**Files:**
- Create: `backend\routes\posts.py`

- [ ] **Step 1: Tạo posts.py — phần CRUD và in-memory progress store**

```python
# backend/routes/posts.py
import uuid
import json
import asyncio
from datetime import datetime
from typing import AsyncGenerator
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.database import get_db
from backend.models import TiktokPost, ResearchBrief, Slide, PostStatus
from backend.schemas import (
    CreatePostRequest, UpdateResearchRequest, ScheduleRequest,
    PostOut, ResearchBriefOut, SlideOut
)
from backend.services import gemini
from backend.services.notebooklm_svc import generate_slide_images, format_slides_as_gamma_text

router = APIRouter()

# In-memory SSE progress store: { post_id_str: { step, progress, done } }
_progress: dict[str, dict] = {}


# ── CRUD ───────────────────────────────────────────────────────────────────

@router.post("/posts", response_model=PostOut, status_code=201)
async def create_post(body: CreatePostRequest, db: AsyncSession = Depends(get_db)):
    post = TiktokPost(topic=body.topic, target_audience=body.target_audience)
    db.add(post)
    await db.commit()
    await db.refresh(post)
    return PostOut(
        id=post.id, topic=post.topic, target_audience=post.target_audience,
        title=post.title, caption=post.caption, hashtags=post.hashtags,
        hook_text=post.hook_text, status=post.status,
        scheduled_at=post.scheduled_at, posted_at=post.posted_at,
        created_at=post.created_at, slide_count=0
    )

@router.get("/posts", response_model=list[PostOut])
async def list_posts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TiktokPost).options(selectinload(TiktokPost.slides)).order_by(TiktokPost.created_at.desc())
    )
    posts = result.scalars().all()
    return [
        PostOut(
            id=p.id, topic=p.topic, target_audience=p.target_audience,
            title=p.title, caption=p.caption, hashtags=p.hashtags,
            hook_text=p.hook_text, status=p.status,
            scheduled_at=p.scheduled_at, posted_at=p.posted_at,
            created_at=p.created_at, slide_count=len(p.slides)
        ) for p in posts
    ]

@router.get("/posts/{post_id}", response_model=PostOut)
async def get_post(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TiktokPost).options(selectinload(TiktokPost.slides)).where(TiktokPost.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")
    return PostOut(
        id=post.id, topic=post.topic, target_audience=post.target_audience,
        title=post.title, caption=post.caption, hashtags=post.hashtags,
        hook_text=post.hook_text, status=post.status,
        scheduled_at=post.scheduled_at, posted_at=post.posted_at,
        created_at=post.created_at, slide_count=len(post.slides)
    )
```

- [ ] **Step 2: Thêm Research Pipeline routes vào posts.py**

Append vào cuối `posts.py`:

```python
# ── Research Pipeline ──────────────────────────────────────────────────────

@router.post("/posts/{post_id}/research", response_model=ResearchBriefOut)
async def generate_research(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TiktokPost).where(TiktokPost.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")

    post.status = PostStatus.researching
    await db.commit()

    brief_data = await gemini.generate_research_brief(post.topic, post.target_audience)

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
async def update_research(post_id: uuid.UUID, body: UpdateResearchRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ResearchBrief).where(ResearchBrief.post_id == post_id))
    brief = result.scalar_one_or_none()
    if not brief:
        raise HTTPException(404, "Research brief not found")
    brief.context_pain = body.context_pain
    brief.solution = body.solution
    brief.data_evidence = body.data_evidence
    brief.call_to_action = body.call_to_action
    await db.commit()
    await db.refresh(brief)
    return ResearchBriefOut.model_validate(brief)

@router.post("/posts/{post_id}/research/approve", status_code=204)
async def approve_research(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TiktokPost).where(TiktokPost.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")
    post.status = PostStatus.scripting
    await db.commit()
```

- [ ] **Step 3: Thêm Script Pipeline routes**

Append vào cuối `posts.py`:

```python
# ── Script Pipeline ────────────────────────────────────────────────────────

@router.post("/posts/{post_id}/script")
async def generate_script(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TiktokPost).options(selectinload(TiktokPost.research_brief)).where(TiktokPost.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post or not post.research_brief:
        raise HTTPException(400, "Research brief required first")

    brief_dict = {
        "context_pain": post.research_brief.context_pain,
        "solution": post.research_brief.solution,
        "data_evidence": post.research_brief.data_evidence,
        "call_to_action": post.research_brief.call_to_action,
    }

    script_data = await gemini.generate_script_and_metadata(
        post.topic, post.target_audience, brief_dict
    )

    # Update post metadata
    post.title = script_data["title"]
    post.caption = script_data["caption"]
    post.hashtags = script_data["hashtags"]
    post.hook_text = script_data["hook_text"]

    # Delete old slides, insert new
    existing_slides = await db.execute(select(Slide).where(Slide.post_id == post_id))
    for s in existing_slides.scalars().all():
        await db.delete(s)

    for slide_data in script_data["slides"]:
        slide = Slide(
            post_id=post_id,
            slide_number=slide_data["slide_number"],
            slide_title=slide_data["slide_title"],
            slide_bullets=slide_data["slide_bullets"],
            visual_prompt=slide_data["visual_prompt"],
        )
        db.add(slide)

    await db.commit()
    await db.refresh(post)

    return {
        "title": post.title,
        "caption": post.caption,
        "hashtags": post.hashtags,
        "hook_text": post.hook_text,
        "slides": script_data["slides"],
    }

@router.post("/posts/{post_id}/script/approve", status_code=204)
async def approve_script(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TiktokPost).where(TiktokPost.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")
    post.status = PostStatus.generating
    await db.commit()
```

- [ ] **Step 4: Thêm Generate + SSE + Slides routes**

Append vào cuối `posts.py`:

```python
# ── Generate Images + SSE ──────────────────────────────────────────────────

async def _run_generation(post_id: str, slides: list, db_url: str):
    """Background task chạy NotebookLM và lưu ảnh vào DB."""
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from backend.config import settings

    engine = create_async_engine(settings.database_url)
    Session = async_sessionmaker(engine)

    async def progress_cb(step: str, progress: int):
        _progress[post_id] = {"step": step, "progress": progress, "done": False}

    script_text = format_slides_as_gamma_text(slides)

    try:
        images = await generate_slide_images(script_text, progress_cb)

        async with Session() as db:
            await progress_cb("saving_to_database", 95)
            for i, img_bytes in enumerate(images):
                result = await db.execute(
                    select(Slide).where(
                        Slide.post_id == uuid.UUID(post_id),
                        Slide.slide_number == i + 1
                    )
                )
                slide = result.scalar_one_or_none()
                if slide:
                    slide.image_data = img_bytes
                else:
                    slide = Slide(
                        post_id=uuid.UUID(post_id),
                        slide_number=i + 1,
                        image_data=img_bytes,
                    )
                    db.add(slide)

            result = await db.execute(select(TiktokPost).where(TiktokPost.id == uuid.UUID(post_id)))
            post = result.scalar_one_or_none()
            if post:
                post.status = PostStatus.ready

            await db.commit()

        _progress[post_id] = {"step": "completed", "progress": 100, "done": True}
    except Exception as e:
        _progress[post_id] = {"step": f"error: {str(e)}", "progress": -1, "done": True}
    finally:
        await engine.dispose()


@router.post("/posts/{post_id}/generate", status_code=202)
async def generate_images(
    post_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(TiktokPost).options(selectinload(TiktokPost.slides)).where(TiktokPost.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")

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

    background_tasks.add_task(_run_generation, post_id_str, slides_data, "")
    return {"message": "Generation started"}


@router.get("/posts/{post_id}/status")
async def stream_status(post_id: uuid.UUID):
    post_id_str = str(post_id)

    async def event_stream() -> AsyncGenerator[str, None]:
        while True:
            state = _progress.get(post_id_str, {"step": "waiting", "progress": 0, "done": False})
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
        select(Slide).where(Slide.post_id == post_id).order_by(Slide.slide_number)
    )
    return [SlideOut.from_orm_with_image(s) for s in result.scalars().all()]

@router.get("/posts/{post_id}/slides/{slide_number}/image")
async def get_slide_image(post_id: uuid.UUID, slide_number: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Slide).where(Slide.post_id == post_id, Slide.slide_number == slide_number)
    )
    slide = result.scalar_one_or_none()
    if not slide or not slide.image_data:
        raise HTTPException(404, "Image not found")
    return Response(content=slide.image_data, media_type="image/png")


# ── Schedule & Post ────────────────────────────────────────────────────────

@router.patch("/posts/{post_id}/schedule", status_code=204)
async def schedule_post(post_id: uuid.UUID, body: ScheduleRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TiktokPost).where(TiktokPost.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")
    post.scheduled_at = body.scheduled_at
    post.status = PostStatus.scheduled
    await db.commit()

@router.patch("/posts/{post_id}/mark-posted", status_code=204)
async def mark_posted(post_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TiktokPost).where(TiktokPost.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")
    post.posted_at = datetime.utcnow()
    post.status = PostStatus.posted
    await db.commit()
```

- [ ] **Step 5: Chạy backend và test các endpoints**

```powershell
cd "d:\notebooklm code"
py -m uvicorn backend.main:app --reload --port 8000
```

Mở browser: `http://localhost:8000/docs` — kiểm tra tất cả endpoints xuất hiện trong Swagger UI.

- [ ] **Step 6: Commit**

```powershell
git add backend\routes\posts.py
git commit -m "feat: all fastapi routes including pipeline and SSE"
```

---

## Task 8: React — Setup & Home Page

**Files:**
- Create: `frontend\src\api.js`
- Create: `frontend\src\App.jsx`
- Create: `frontend\src\pages\Home.jsx`
- Modify: `frontend\src\main.jsx`

- [ ] **Step 1: Tạo api.js**

```javascript
// frontend/src/api.js
import axios from 'axios'

const api = axios.create({ baseURL: 'http://localhost:8000/api' })

export const createPost = (topic, target_audience) =>
  api.post('/posts', { topic, target_audience }).then(r => r.data)

export const listPosts = () =>
  api.get('/posts').then(r => r.data)

export const getPost = (id) =>
  api.get(`/posts/${id}`).then(r => r.data)

export const generateResearch = (id) =>
  api.post(`/posts/${id}/research`).then(r => r.data)

export const updateResearch = (id, data) =>
  api.patch(`/posts/${id}/research`, data).then(r => r.data)

export const approveResearch = (id) =>
  api.post(`/posts/${id}/research/approve`)

export const generateScript = (id) =>
  api.post(`/posts/${id}/script`).then(r => r.data)

export const approveScript = (id) =>
  api.post(`/posts/${id}/script/approve`)

export const startGenerate = (id) =>
  api.post(`/posts/${id}/generate`).then(r => r.data)

export const listSlides = (id) =>
  api.get(`/posts/${id}/slides`).then(r => r.data)

export const getSlideImageUrl = (id, slideNum) =>
  `http://localhost:8000/api/posts/${id}/slides/${slideNum}/image`

export const schedulePost = (id, scheduled_at) =>
  api.patch(`/posts/${id}/schedule`, { scheduled_at })

export const markPosted = (id) =>
  api.patch(`/posts/${id}/mark-posted`)
```

- [ ] **Step 2: Tạo App.jsx với routing**

```jsx
// frontend/src/App.jsx
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Home from './pages/Home'
import Post from './pages/Post'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/posts/:id" element={<Post />} />
      </Routes>
    </BrowserRouter>
  )
}
```

- [ ] **Step 3: Cập nhật main.jsx**

```jsx
// frontend/src/main.jsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)
```

- [ ] **Step 4: Tạo Home.jsx**

```jsx
// frontend/src/pages/Home.jsx
import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { listPosts, createPost } from '../api'

const STATUS_LABEL = {
  draft: 'Nháp', researching: 'Đang research', scripting: 'Đang tạo script',
  generating: 'Đang tạo ảnh', ready: 'Sẵn sàng', scheduled: 'Đã lên lịch', posted: 'Đã đăng'
}

export default function Home() {
  const [posts, setPosts] = useState([])
  const [showCreate, setShowCreate] = useState(false)
  const [topic, setTopic] = useState('')
  const [audience, setAudience] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    listPosts().then(setPosts)
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    if (!topic.trim()) return
    setLoading(true)
    try {
      const post = await createPost(topic, audience)
      navigate(`/posts/${post.id}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 800, margin: '0 auto', padding: 24 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>TikTok Content</h1>
        <button onClick={() => setShowCreate(true)}>+ Tạo bài mới</button>
      </div>

      {showCreate && (
        <form onSubmit={handleCreate} style={{ background: '#f5f5f5', padding: 16, marginBottom: 24, borderRadius: 8 }}>
          <div style={{ marginBottom: 12 }}>
            <label>Chủ đề *</label><br />
            <input
              value={topic} onChange={e => setTopic(e.target.value)}
              placeholder="VD: AI sẽ thay thế lập trình viên"
              style={{ width: '100%', padding: 8, marginTop: 4 }}
              required
            />
          </div>
          <div style={{ marginBottom: 12 }}>
            <label>Đối tượng</label><br />
            <input
              value={audience} onChange={e => setAudience(e.target.value)}
              placeholder="VD: lập trình viên Việt Nam"
              style={{ width: '100%', padding: 8, marginTop: 4 }}
            />
          </div>
          <button type="submit" disabled={loading}>
            {loading ? 'Đang tạo...' : 'Bắt đầu Research →'}
          </button>
          <button type="button" onClick={() => setShowCreate(false)} style={{ marginLeft: 8 }}>Hủy</button>
        </form>
      )}

      {posts.length === 0 ? (
        <p style={{ color: '#888' }}>Chưa có bài nào. Tạo bài đầu tiên!</p>
      ) : (
        <div>
          {posts.map(post => (
            <div
              key={post.id}
              onClick={() => navigate(`/posts/${post.id}`)}
              style={{ border: '1px solid #ddd', borderRadius: 8, padding: 16, marginBottom: 12, cursor: 'pointer' }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <strong>{post.topic}</strong>
                <span style={{ color: '#666', fontSize: 13 }}>{STATUS_LABEL[post.status] || post.status}</span>
              </div>
              {post.title && <p style={{ color: '#444', margin: '4px 0 0' }}>{post.title}</p>}
              <small style={{ color: '#999' }}>{post.slide_count} slides · {new Date(post.created_at).toLocaleDateString('vi-VN')}</small>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 5: Verify Home page hiển thị**

```powershell
cd "d:\notebooklm code\frontend"
npm run dev
```

Mở `http://localhost:5173` — kiểm tra trang chủ hiển thị, nút "+ Tạo bài mới" hoạt động.

- [ ] **Step 6: Commit**

```powershell
git add frontend\src\
git commit -m "feat: react home page with create post form"
```

---

## Task 9: React — Post Wizard (3 bước)

**Files:**
- Create: `frontend\src\pages\Post.jsx`
- Create: `frontend\src\components\ResearchBrief.jsx`
- Create: `frontend\src\components\ScriptEditor.jsx`
- Create: `frontend\src\components\ProgressBar.jsx`
- Create: `frontend\src\components\SlideGallery.jsx`

- [ ] **Step 1: Tạo ResearchBrief.jsx**

```jsx
// frontend/src/components/ResearchBrief.jsx
import { useState } from 'react'
import { updateResearch, approveResearch } from '../api'

export default function ResearchBrief({ postId, brief, onApproved }) {
  const [data, setData] = useState(brief)
  const [saving, setSaving] = useState(false)

  const handleChange = (field, value) => setData(d => ({ ...d, [field]: value }))

  const handleApprove = async () => {
    setSaving(true)
    try {
      await updateResearch(postId, data)
      await approveResearch(postId)
      onApproved()
    } finally {
      setSaving(false)
    }
  }

  const fields = [
    { key: 'context_pain', label: '1. Bối cảnh & Nỗi đau' },
    { key: 'solution', label: '2. Giải pháp & Tư duy mới' },
    { key: 'data_evidence', label: '3. Dữ liệu & Bằng chứng' },
    { key: 'call_to_action', label: '4. Hành động (CTA)' },
  ]

  return (
    <div>
      <h2>Research Brief</h2>
      {fields.map(f => (
        <div key={f.key} style={{ marginBottom: 16 }}>
          <label style={{ fontWeight: 'bold' }}>{f.label}</label>
          <textarea
            value={data[f.key] || ''}
            onChange={e => handleChange(f.key, e.target.value)}
            rows={5}
            style={{ width: '100%', padding: 8, marginTop: 4, boxSizing: 'border-box' }}
          />
        </div>
      ))}
      <button onClick={handleApprove} disabled={saving}>
        {saving ? 'Đang lưu...' : 'Duyệt & Tiếp →'}
      </button>
    </div>
  )
}
```

- [ ] **Step 2: Tạo ScriptEditor.jsx**

```jsx
// frontend/src/components/ScriptEditor.jsx
import { useState } from 'react'
import { approveScript } from '../api'

export default function ScriptEditor({ postId, scriptData, onApproved }) {
  const [loading, setLoading] = useState(false)

  const handleApprove = async () => {
    setLoading(true)
    try {
      await approveScript(postId)
      onApproved()
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2>Script & Metadata TikTok</h2>

      <div style={{ background: '#f9f9f9', padding: 16, borderRadius: 8, marginBottom: 16 }}>
        <p><strong>Tiêu đề:</strong> {scriptData.title}</p>
        <p><strong>Hook:</strong> {scriptData.hook_text}</p>
        <p><strong>Caption:</strong> {scriptData.caption}</p>
        <p><strong>Hashtags:</strong> {scriptData.hashtags?.join(' ')}</p>
      </div>

      <h3>Preview Slides ({scriptData.slides?.length} slides)</h3>
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}>
        {scriptData.slides?.map(s => (
          <div key={s.slide_number} style={{ border: '1px solid #ddd', borderRadius: 6, padding: 10, width: 160 }}>
            <strong style={{ fontSize: 12 }}>Slide {s.slide_number}</strong>
            <p style={{ fontSize: 11, fontWeight: 'bold', margin: '4px 0' }}>{s.slide_title}</p>
            {s.slide_bullets?.slice(0, 2).map((b, i) => (
              <p key={i} style={{ fontSize: 10, color: '#555', margin: '2px 0' }}>• {b}</p>
            ))}
          </div>
        ))}
      </div>

      <button onClick={handleApprove} disabled={loading}>
        {loading ? 'Đang xử lý...' : 'Duyệt & Tạo ảnh →'}
      </button>
    </div>
  )
}
```

- [ ] **Step 3: Tạo ProgressBar.jsx**

```jsx
// frontend/src/components/ProgressBar.jsx
import { useEffect, useState } from 'react'

const STEP_LABELS = {
  starting: 'Đang khởi động...',
  notebooklm_creating_notebook: 'Tạo NotebookLM notebook...',
  notebooklm_adding_source: 'Thêm nội dung vào notebook...',
  notebooklm_generating_slides: 'NotebookLM đang tạo slides...',
  converting_pdf_to_images: 'Chuyển PDF sang ảnh...',
  saving_to_database: 'Lưu ảnh vào database...',
  completed: 'Hoàn tất!',
  waiting: 'Đang chờ...',
}

export default function ProgressBar({ postId, onCompleted }) {
  const [state, setState] = useState({ step: 'starting', progress: 0 })

  useEffect(() => {
    const es = new EventSource(`http://localhost:8000/api/posts/${postId}/status`)
    es.onmessage = (e) => {
      const data = JSON.parse(e.data)
      setState(data)
      if (data.done) {
        es.close()
        if (data.progress === 100) onCompleted()
      }
    }
    es.onerror = () => es.close()
    return () => es.close()
  }, [postId])

  const label = STEP_LABELS[state.step] || state.step

  return (
    <div style={{ textAlign: 'center', padding: 40 }}>
      <h2>Đang tạo slide...</h2>
      <p style={{ color: '#666' }}>{label}</p>
      <div style={{ background: '#eee', borderRadius: 8, height: 20, margin: '16px auto', maxWidth: 400 }}>
        <div
          style={{
            background: state.progress < 0 ? '#e74c3c' : '#2ecc71',
            width: `${Math.max(0, state.progress)}%`,
            height: '100%',
            borderRadius: 8,
            transition: 'width 0.5s',
          }}
        />
      </div>
      <p style={{ fontWeight: 'bold' }}>{state.progress >= 0 ? `${state.progress}%` : 'Lỗi'}</p>
    </div>
  )
}
```

- [ ] **Step 4: Tạo SlideGallery.jsx**

```jsx
// frontend/src/components/SlideGallery.jsx
import { getSlideImageUrl, markPosted } from '../api'

export default function SlideGallery({ postId, slides, post }) {
  const handleMarkPosted = async () => {
    await markPosted(postId)
    alert('Đã đánh dấu là đã đăng!')
  }

  const handleDownloadAll = () => {
    slides.forEach((slide, i) => {
      if (!slide.has_image) return
      const a = document.createElement('a')
      a.href = getSlideImageUrl(postId, slide.slide_number)
      a.download = `slide_${slide.slide_number}.png`
      a.click()
    })
  }

  return (
    <div>
      <h2>Gallery — {slides.length} slides</h2>

      <div style={{ background: '#f9f9f9', padding: 16, borderRadius: 8, marginBottom: 16 }}>
        <p><strong>{post.title}</strong></p>
        <p style={{ color: '#666' }}>{post.caption}</p>
        <p style={{ color: '#888', fontSize: 13 }}>{post.hashtags?.join(' ')}</p>
      </div>

      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginBottom: 20 }}>
        {slides.map(slide => (
          <div key={slide.slide_number} style={{ textAlign: 'center' }}>
            {slide.has_image ? (
              <img
                src={getSlideImageUrl(postId, slide.slide_number)}
                alt={`Slide ${slide.slide_number}`}
                style={{ width: 180, height: 101, objectFit: 'cover', border: '1px solid #ddd', borderRadius: 4 }}
              />
            ) : (
              <div style={{ width: 180, height: 101, background: '#eee', display: 'flex', alignItems: 'center', justifyContent: 'center', borderRadius: 4 }}>
                <span style={{ color: '#999', fontSize: 12 }}>Chưa có ảnh</span>
              </div>
            )}
            <p style={{ fontSize: 11, marginTop: 4 }}>{slide.slide_number}. {slide.slide_title}</p>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', gap: 8 }}>
        <button onClick={handleDownloadAll}>Tải xuống tất cả</button>
        <button onClick={handleMarkPosted} style={{ background: '#2ecc71', color: 'white', border: 'none', padding: '8px 16px', borderRadius: 4 }}>
          Đã đăng ✓
        </button>
      </div>
    </div>
  )
}
```

- [ ] **Step 5: Tạo Post.jsx (Wizard container)**

```jsx
// frontend/src/pages/Post.jsx
import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getPost, generateResearch, generateScript, startGenerate, listSlides } from '../api'
import ResearchBrief from '../components/ResearchBrief'
import ScriptEditor from '../components/ScriptEditor'
import ProgressBar from '../components/ProgressBar'
import SlideGallery from '../components/SlideGallery'

const STEPS = ['research', 'script', 'generating', 'gallery']

function statusToStep(status) {
  if (['draft', 'researching'].includes(status)) return 'research'
  if (status === 'scripting') return 'script'
  if (status === 'generating') return 'generating'
  return 'gallery'
}

export default function Post() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [post, setPost] = useState(null)
  const [brief, setBrief] = useState(null)
  const [scriptData, setScriptData] = useState(null)
  const [slides, setSlides] = useState([])
  const [step, setStep] = useState('research')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    loadPost()
  }, [id])

  const loadPost = async () => {
    const p = await getPost(id)
    setPost(p)
    setStep(statusToStep(p.status))
    if (['ready', 'scheduled', 'posted'].includes(p.status)) {
      const s = await listSlides(id)
      setSlides(s)
    }
  }

  const handleStartResearch = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await generateResearch(id)
      setBrief(data)
    } catch (e) {
      setError('Lỗi khi gọi Gemini. Kiểm tra GEMINI_API_KEY.')
    } finally {
      setLoading(false)
    }
  }

  const handleResearchApproved = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await generateScript(id)
      setScriptData(data)
      setStep('script')
    } catch (e) {
      setError('Lỗi khi tạo script.')
    } finally {
      setLoading(false)
    }
  }

  const handleScriptApproved = async () => {
    setStep('generating')
    await startGenerate(id)
  }

  const handleGenerationCompleted = async () => {
    const s = await listSlides(id)
    setSlides(s)
    const p = await getPost(id)
    setPost(p)
    setStep('gallery')
  }

  if (!post) return <div style={{ padding: 24 }}>Đang tải...</div>

  return (
    <div style={{ maxWidth: 900, margin: '0 auto', padding: 24 }}>
      <button onClick={() => navigate('/')} style={{ marginBottom: 16 }}>← Quay lại</button>
      <h1>{post.topic}</h1>

      {/* Step indicator */}
      <div style={{ display: 'flex', gap: 8, marginBottom: 24 }}>
        {['Research', 'Script', 'Tạo ảnh', 'Gallery'].map((label, i) => {
          const s = STEPS[i]
          const active = step === s
          const done = STEPS.indexOf(step) > i
          return (
            <div key={s} style={{
              padding: '6px 14px', borderRadius: 20, fontSize: 13,
              background: active ? '#2ecc71' : done ? '#a8e6c0' : '#eee',
              fontWeight: active ? 'bold' : 'normal'
            }}>
              {label}
            </div>
          )
        })}
      </div>

      {error && <div style={{ color: 'red', marginBottom: 16 }}>{error}</div>}

      {step === 'research' && !brief && (
        <div>
          <p>Nhấn để Gemini research chủ đề theo framework skill-script.</p>
          <button onClick={handleStartResearch} disabled={loading}>
            {loading ? 'Đang research...' : 'Bắt đầu Research →'}
          </button>
        </div>
      )}

      {step === 'research' && brief && (
        <ResearchBrief
          postId={id}
          brief={brief}
          onApproved={handleResearchApproved}
        />
      )}

      {step === 'script' && scriptData && (
        <ScriptEditor
          postId={id}
          scriptData={scriptData}
          onApproved={handleScriptApproved}
        />
      )}

      {step === 'generating' && (
        <ProgressBar postId={id} onCompleted={handleGenerationCompleted} />
      )}

      {step === 'gallery' && (
        <SlideGallery postId={id} slides={slides} post={post} />
      )}
    </div>
  )
}
```

- [ ] **Step 6: Test toàn bộ flow**

```powershell
# Terminal 1 — Backend
cd "d:\notebooklm code"
py -m uvicorn backend.main:app --reload --port 8000

# Terminal 2 — Frontend
cd "d:\notebooklm code\frontend"
npm run dev
```

Mở `http://localhost:5173` và test full flow:
1. Tạo bài mới với topic "AI sẽ thay thế lập trình viên"
2. Nhấn "Bắt đầu Research" → kiểm tra Research Brief xuất hiện
3. Nhấn "Duyệt & Tiếp" → kiểm tra Script Editor xuất hiện với slides preview
4. Nhấn "Duyệt & Tạo ảnh" → kiểm tra progress bar hiển thị
5. Đợi NotebookLM hoàn tất → kiểm tra gallery hiển thị ảnh

- [ ] **Step 7: Commit**

```powershell
git add frontend\src\
git commit -m "feat: complete wizard UI with research, script, progress, and gallery steps"
```

---

## Self-Review

**Spec coverage check:**
- ✅ 1 topic = 1 TikTok post (tiktok_posts table)
- ✅ Research Brief 4 phần (ResearchBrief model + Gemini service)
- ✅ Script + TikTok metadata gen cùng lúc (generate_script_and_metadata)
- ✅ slide_title, slide_bullets, visual_prompt, title, caption, hashtags, hook_text
- ✅ NotebookLM gen slide-deck → PDF → PNG (notebooklm_svc.py)
- ✅ SSE progress stream (EventSource + background task)
- ✅ Lưu image_data BYTEA vào PostgreSQL
- ✅ User approval gate giữa Research và Script
- ✅ User approval gate giữa Script và Generate
- ✅ Gallery hiển thị ảnh
- ✅ Schedule + mark-posted
- ✅ skill-script.md inject vào Gemini system_instruction

**Type consistency check:**
- `PostOut.slide_count` computed từ `len(post.slides)` — consistent
- `SlideOut.has_image` computed từ `slide.image_data is not None` — consistent
- `format_slides_as_gamma_text(slides)` nhận `list[dict]` với keys `slide_number, slide_title, slide_bullets, visual_prompt` — consistent với `_run_generation` task

**Known runtime dependency:**
- NotebookLM phải đã login (`notebooklm login`) trước khi chạy generate step
- Gemini API key phải hợp lệ trong `.env`

---

**Plan lưu tại:** `docs/superpowers/plans/2026-05-08-tiktok-content-generator.md`

Hai lựa chọn thực thi:

**1. Subagent-Driven (khuyến nghị)** — Dispatch subagent riêng cho từng task, review giữa các task, dễ debug

**2. Inline Execution** — Chạy tất cả task trong session hiện tại theo thứ tự

Bạn chọn hướng nào?

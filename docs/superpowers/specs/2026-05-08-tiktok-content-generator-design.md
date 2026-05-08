# TikTok Content Generator — Design Spec
**Ngày:** 2026-05-08
**Trạng thái:** Approved

## Tổng quan

Web app tự động tạo nội dung TikTok dạng carousel/slideshow từ một chủ đề người dùng nhập vào. Hệ thống dùng Gemini để nghiên cứu và viết script theo framework `skill-script.txt`, NotebookLM để tạo ảnh slide, sau đó lưu toàn bộ nội dung (ảnh + metadata TikTok) vào PostgreSQL.

**1 chủ đề = 1 bài TikTok = nhiều ảnh slide (carousel 7-9 ảnh)**

---

## Tech Stack

| Layer | Công nghệ |
|---|---|
| Frontend | React |
| Backend | FastAPI (Python) |
| AI Research + Script | Gemini API (Google) |
| Slide Generation | notebooklm-py |
| PDF → Image | pdf2image |
| Database | PostgreSQL |

---

## Kiến trúc tổng thể

```
┌─────────────────────────────────────────────────────────┐
│                     React Frontend                       │
│  [Nhập topic] → [Xem Research Brief] → [Xem Slide]     │
│                        ↕ HTTP / SSE                      │
├─────────────────────────────────────────────────────────┤
│                   FastAPI Backend                        │
│                                                          │
│  ┌──────────────┐  ┌─────────────┐  ┌───────────────┐  │
│  │ Gemini Svc   │  │NotebookLM   │  │  PDF→Image    │  │
│  │(Research +   │  │Svc (tạo     │  │  Converter    │  │
│  │ Slide script)│  │ slide-deck) │  │  (pdf2image)  │  │
│  └──────────────┘  └─────────────┘  └───────────────┘  │
│                        ↕                                 │
├─────────────────────────────────────────────────────────┤
│                   PostgreSQL                             │
│  tiktok_posts | research_briefs | slides                │
└─────────────────────────────────────────────────────────┘
```

---

## Pipeline (Step-by-step với User Approval Gate)

```
Bước 1: Nhập topic → Gemini gen Research Brief (4 phần)
         ↓ [User xem, chỉnh sửa, nhấn "Duyệt"]
Bước 2: Gemini gen Slide Script + TikTok metadata
        (slide_title, bullets, visual_prompt, title, caption, hashtags, hook)
         ↓ [User xem, nhấn "Duyệt & Tạo ảnh"]
Bước 3: NotebookLM tạo slide-deck PDF → pdf2image → PNG
         ↓ [Lưu ảnh vào PostgreSQL]
Bước 4: Hiển thị gallery + quản lý đăng bài
```

---

## Database Schema

```sql
-- 1 chủ đề = 1 bài TikTok hoàn chỉnh
tiktok_posts
├── id              UUID PRIMARY KEY
├── topic           TEXT          -- "AI sẽ thay thế lập trình viên"
├── target_audience TEXT          -- đối tượng người xem
├── title           TEXT          -- tiêu đề bài TikTok
├── caption         TEXT          -- caption nội dung
├── hashtags        TEXT[]        -- ["#AI", "#LapTrinh", "#CongNghe"]
├── hook_text       TEXT          -- câu hook 3 giây đầu video
├── status          ENUM(draft, researching, scripting,
│                        generating, ready, scheduled, posted)
├── scheduled_at    TIMESTAMPTZ
├── posted_at       TIMESTAMPTZ
└── created_at      TIMESTAMPTZ

-- Research Brief trung gian (Step 1 của skill-script.txt)
research_briefs
├── id              UUID PRIMARY KEY
├── post_id         UUID → tiktok_posts.id
├── context_pain    TEXT          -- Phần 1: Bối cảnh & Nỗi đau
├── solution        TEXT          -- Phần 2: Giải pháp & Tư duy mới
├── data_evidence   TEXT          -- Phần 3: Dữ liệu & Bằng chứng
├── call_to_action  TEXT          -- Phần 4: CTA
└── created_at      TIMESTAMPTZ

-- Các ảnh slide trong 1 bài TikTok (carousel 7-9 ảnh)
slides
├── id              UUID PRIMARY KEY
├── post_id         UUID → tiktok_posts.id
├── slide_number    INT           -- thứ tự ảnh: 1, 2, ..., 9
├── slide_title     TEXT          -- tiêu đề slide ≤7 chữ
├── slide_bullets   JSONB         -- ["bullet 1", "bullet 2", "bullet 3"]
├── visual_prompt   TEXT          -- prompt mô tả ảnh
├── image_data      BYTEA         -- ảnh PNG từ NotebookLM
└── created_at      TIMESTAMPTZ
```

**Quan hệ:**
```
tiktok_posts (1)
    ├── research_briefs (1)   ← nội dung trung gian, user có thể duyệt
    └── slides (nhiều)        ← 7-9 ảnh carousel của bài TikTok
```

---

## API Endpoints

```
POST   /api/posts                        # Tạo bài mới
GET    /api/posts                        # Danh sách bài TikTok
GET    /api/posts/{id}                   # Chi tiết 1 bài

# Pipeline Step 1 — Research
POST   /api/posts/{id}/research          # Gemini gen Research Brief
PATCH  /api/posts/{id}/research          # User chỉnh sửa Research Brief
POST   /api/posts/{id}/research/approve  # User duyệt → sang Step 2

# Pipeline Step 2 — Script
POST   /api/posts/{id}/script            # Gemini gen Slide Script + TikTok metadata
POST   /api/posts/{id}/script/approve    # User duyệt → sang Step 3

# Pipeline Step 3 — Generate Images
POST   /api/posts/{id}/generate          # NotebookLM → PDF → PNG → DB
GET    /api/posts/{id}/status            # SSE stream: live progress

# Slides
GET    /api/posts/{id}/slides            # Danh sách slides
GET    /api/posts/{id}/slides/{num}/image  # Ảnh PNG của slide

# Quản lý đăng bài
PATCH  /api/posts/{id}/schedule          # Lên lịch đăng { scheduled_at }
PATCH  /api/posts/{id}/mark-posted       # Đánh dấu đã đăng
```

**SSE Progress Events:**
```json
{ "step": "notebooklm_creating_notebook", "progress": 10 }
{ "step": "notebooklm_adding_source",     "progress": 30 }
{ "step": "notebooklm_generating_slides", "progress": 60 }
{ "step": "converting_pdf_to_images",     "progress": 80 }
{ "step": "saving_to_database",           "progress": 95 }
{ "step": "completed",                    "progress": 100 }
```

---

## Cấu trúc thư mục

```
notebooklm-code/
├── backend/
│   ├── main.py
│   ├── models.py            # SQLAlchemy models
│   ├── db.py                # PostgreSQL connection
│   └── services/
│       ├── gemini.py        # Gemini API: research + script generation
│       └── notebooklm.py    # notebooklm-py: slide-deck generation
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── Home.jsx         # Danh sách bài TikTok
│       │   └── Post.jsx         # Wizard 3 bước
│       └── components/
│           ├── ResearchBrief.jsx
│           ├── ScriptEditor.jsx
│           ├── ProgressBar.jsx
│           └── SlideGallery.jsx
├── skill-script.txt
└── docs/
    └── superpowers/
        └── specs/
            └── 2026-05-08-tiktok-content-generator-design.md
```

---

## UI Flow

```
Trang chủ → Danh sách bài TikTok + nút [+ Tạo bài mới]

Tạo bài mới:
  Nhập chủ đề + đối tượng → [Bắt đầu Research]

Wizard Step 1 — Research Brief:
  Hiển thị 4 phần Research Brief (có thể edit)
  → [Duyệt & Tiếp]

Wizard Step 2 — Script & Metadata:
  Tiêu đề, Caption, Hook, Hashtags (có thể edit)
  Preview 7-9 slide (title + bullets)
  → [Duyệt & Tạo ảnh]

Wizard Step 3 — Đang xử lý:
  Progress bar SSE real-time

Kết quả — Gallery:
  9 ảnh slide hiển thị theo thứ tự
  [Tải xuống tất cả] [Lên lịch đăng] [Đã đăng ✓]
```

---

## Skill Script Integration

Hệ thống dùng `skill-script.txt` làm system prompt cho Gemini:
- **Bước 1:** Gemini đóng vai "chuyên gia tư vấn chiến lược 20 năm", gen Research Brief 4 phần
- **Bước 2:** Gemini gen Slide Script đúng format (tiêu đề ≤7 chữ, bullet ≤15 chữ, visual prompt chi tiết) + đồng thời gen TikTok metadata (title, caption, hashtags, hook_text). Slide script text này sau đó được add làm source vào NotebookLM notebook để gen slide-deck PDF.
- Số slide mặc định: 7-9 theo độ phức tạp chủ đề

---

## Constraints & Notes

- NotebookLM slide generation có thể mất 2-5 phút → dùng SSE để hiển thị progress
- Ảnh lưu dạng BYTEA trong PostgreSQL (phù hợp prototype, có thể migrate sang S3 sau)
- `skill-script.txt` được đọc từ file và inject vào Gemini prompt, không hardcode
- Ngôn ngữ mặc định: Tiếng Việt

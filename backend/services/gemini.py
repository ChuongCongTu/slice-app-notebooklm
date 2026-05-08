# backend/services/gemini.py
import json
import asyncio
from google import genai
from google.genai import types
from backend.config import settings

_client = genai.Client(api_key=settings.gemini_api_key)
_MODEL = "gemini-2.0-flash"


def _load_skill_script() -> str:
    with open(settings.skill_script_path, "r", encoding="utf-8") as f:
        return f.read()


def _make_config(json_mode: bool = True) -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        system_instruction=_load_skill_script(),
        response_mime_type="application/json" if json_mode else None,
    )


async def _generate(prompt: str, json_mode: bool = True) -> str:
    config = _make_config(json_mode)
    response = await asyncio.to_thread(
        _client.models.generate_content,
        model=_MODEL,
        config=config,
        contents=prompt,
    )
    return response.text


async def generate_research_brief(topic: str, audience: str) -> dict:
    """
    Returns dict with keys: context_pain, solution, data_evidence, call_to_action
    """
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

    try:
        text = await _generate(prompt, json_mode=True)
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Gemini trả về JSON không hợp lệ: {e}") from e
    except Exception as e:
        raise RuntimeError(f"Gemini API lỗi (research): {e}") from e


async def generate_script_and_metadata(
    topic: str,
    audience: str,
    research_brief: dict,
) -> dict:
    """
    Returns dict with keys: title, caption, hashtags, hook_text, slides
    slides is a list of dicts with: slide_number, slide_title, slide_bullets, visual_prompt
    """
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

    try:
        text = await _generate(prompt, json_mode=True)
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Gemini trả về JSON không hợp lệ: {e}") from e
    except Exception as e:
        raise RuntimeError(f"Gemini API lỗi (script): {e}") from e

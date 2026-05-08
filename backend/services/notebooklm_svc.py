# backend/services/notebooklm_svc.py
import os
import uuid
import tempfile
import asyncio
import fitz  # pymupdf
from typing import Callable, Awaitable, Optional
from notebooklm import NotebookLMClient


async def generate_slide_images(
    slide_script_text: str,
    progress_callback: Optional[Callable[[str, int], Awaitable[None]]] = None,
) -> list[bytes]:
    """
    Takes slide script plain text -> creates NotebookLM notebook -> generates
    slide-deck PDF -> converts each PDF page to PNG bytes.

    Args:
        slide_script_text: Plain text content of the slide script to add as source.
        progress_callback: Optional async callable(step: str, progress: int).

    Returns:
        List of PNG image bytes, one per slide page.
    """
    tmp_pdf_path: Optional[str] = None
    tmp_txt_path: Optional[str] = None

    try:
        async with await NotebookLMClient.from_storage() as client:
            # Step 1: Create notebook
            if progress_callback:
                await progress_callback("notebooklm_creating_notebook", 10)
            notebook_title = f"TikTok Script {uuid.uuid4().hex[:8]}"
            nb = await client.notebooks.create(notebook_title)

            # Step 2: Write script to temp file and add as source
            if progress_callback:
                await progress_callback("notebooklm_adding_source", 30)
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".txt", delete=False, encoding="utf-8"
            ) as f:
                f.write(slide_script_text)
                tmp_txt_path = f.name

            await client.sources.add_file(nb.id, tmp_txt_path, wait=True)

            # Step 3: Generate slide-deck
            if progress_callback:
                await progress_callback("notebooklm_generating_slides", 50)
            status = await client.artifacts.generate_slide_deck(nb.id)
            await client.artifacts.wait_for_completion(nb.id, status.task_id)

            if progress_callback:
                await progress_callback("notebooklm_generating_slides", 70)

            # Step 4: Download PDF to temp file
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
                tmp_pdf_path = f.name
            await client.artifacts.download_slide_deck(nb.id, tmp_pdf_path)

            # Step 5: Cleanup notebook
            try:
                await client.notebooks.delete(nb.id)
            except Exception:
                pass  # cleanup failure is non-critical

    finally:
        if tmp_txt_path and os.path.exists(tmp_txt_path):
            os.unlink(tmp_txt_path)

    # Step 6: Convert PDF pages to PNG with pymupdf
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
    """
    Converts list of slide dicts to plain text format for NotebookLM source.

    Each slide dict must have: slide_number, slide_title, slide_bullets (list), visual_prompt
    """
    lines = []
    for s in slides:
        lines.append(f"SLIDE {s['slide_number']}: {s['slide_title']}")
        lines.append("")
        lines.append("Noi dung:")
        for bullet in s.get("slide_bullets", []):
            lines.append(f"- {bullet}")
        lines.append("")
        lines.append(f"Visual Prompt: {s['visual_prompt']}")
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)

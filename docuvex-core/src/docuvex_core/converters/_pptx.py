# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""PowerPoint (.pptx) converter extracting text from slides."""

from __future__ import annotations

from typing import Any, BinaryIO

from .._base import ConversionResult, DocumentConverter
from .._exceptions import ConversionAttemptFailed, MissingDependencyError
from .._stream_info import StreamInfo


class PptxConverter(DocumentConverter):
    """Converts PowerPoint presentations to Markdown slide by slide."""

    @property
    def name(self) -> str:
        return "PptxConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext == ".pptx":
            return True
        if "presentationml" in mime:
            return True
        cur = file_stream.tell()
        try:
            import zipfile
            file_stream.seek(0)
            with zipfile.ZipFile(file_stream) as zf:
                return any(n.startswith("ppt/slides/slide") for n in zf.namelist())
        except Exception:
            return False
        finally:
            file_stream.seek(cur)

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **options: Any,
    ) -> ConversionResult:
        try:
            from pptx import Presentation
        except ImportError as exc:
            from .._exceptions import MissingDependencyError
            raise MissingDependencyError("pptx", "python-pptx") from exc

        try:
            file_stream.seek(0)
            prs = Presentation(file_stream)
            total = len(prs.slides)
            lines: list[str] = []

            for idx, slide in enumerate(prs.slides, start=1):
                slide_title = f"Slide {idx}"
                slide_text: list[str] = []

                for shape in slide.shapes:
                    if not shape.has_text_frame:
                        continue
                    for para in shape.text_frame.paragraphs:
                        text = "".join(run.text for run in para.runs).strip()
                        if not text:
                            continue
                        # Use first paragraph as slide title
                        if para.level == 0 and slide_text == []:
                            slide_title = text
                        else:
                            bullet = "- " if para.level > 0 else "  - "
                            slide_text.append(bullet + text)

                lines.append(f"## {slide_title}")
                lines.append("")
                if slide_text:
                    lines.extend(slide_text)
                    lines.append("")

                # Add notes if present
                if slide.has_notes_slide and slide.notes_slide:
                    notes = slide.notes_slide.notes_text_frame.text.strip()
                    if notes:
                        lines.append(f"> **Notes:** {notes}")
                        lines.append("")

            markdown = "\n".join(lines).strip()
            title = stream_info.filename

            return ConversionResult(
                markdown=markdown + "\n" if markdown else "",
                title=title,
                source_format="pptx",
                converter_used=self.name,
                metadata={"slides": total},
            )
        except Exception as exc:
            raise ConversionAttemptFailed(self.name, f"PPTX conversion failed: {exc}") from exc

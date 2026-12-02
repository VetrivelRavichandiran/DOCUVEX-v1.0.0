# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Word (.docx) converter using mammoth for structure-preserving conversion."""

from __future__ import annotations

from typing import Any, BinaryIO

from .._base import ConversionResult, DocumentConverter
from .._exceptions import ConversionAttemptFailed, MissingDependencyError
from .._stream_info import StreamInfo


class DocxConverter(DocumentConverter):
    """Converts Word documents to Markdown preserving headings, lists, tables."""

    @property
    def name(self) -> str:
        return "DocxConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext == ".docx":
            return True
        if "wordprocessingml" in mime or "vnd.openxmlformats-officedocument.wordprocessingml" in mime:
            return True
        # ZIP with docx internal structure
        cur = file_stream.tell()
        try:
            import zipfile
            file_stream.seek(0)
            with zipfile.ZipFile(file_stream) as zf:
                return "word/document.xml" in zf.namelist()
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
            import mammoth
        except ImportError as exc:
            from .._exceptions import MissingDependencyError
            raise MissingDependencyError("docx", "mammoth") from exc

        try:
            file_stream.seek(0)
            result = mammoth.convert_to_markdown(file_stream)
            markdown = result.value

            # Map mammoth's heading markers to proper ATX headings
            markdown = self._fix_headings(markdown)

            warnings = [str(w) for w in result.messages]

            title = stream_info.filename
            return ConversionResult(
                markdown=markdown.strip() + "\n" if markdown.strip() else "",
                title=title,
                source_format="docx",
                converter_used=self.name,
                warnings=warnings,
                metadata={"conversion_messages": len(warnings)},
            )
        except Exception as exc:
            raise ConversionAttemptFailed(self.name, f"DOCX conversion failed: {exc}") from exc

    @staticmethod
    def _fix_headings(markdown: str) -> str:
        """Mammoth uses ====/---- underlines; convert to ATX # style."""
        import re
        lines = markdown.split("\n")
        out: list[str] = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if i + 1 < len(lines) and set(lines[i + 1].strip()) in ({"="}, {"-"}):
                level = 1 if lines[i + 1].strip() == "=" else 2
                out.append("#" * level + " " + line.strip())
                i += 2
                continue
            out.append(line)
            i += 1
        return "\n".join(out)

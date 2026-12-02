# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Plain text converter — the universal fallback."""

from __future__ import annotations

import io
import re
from typing import Any, BinaryIO, Optional

from .._base import ConversionResult, DocumentConverter
from .._stream_info import StreamInfo

_TEXT_MIME_PREFIXES = (
    "text/",
    "application/json",
    "application/xml",
    "application/xhtml+xml",
    "application/javascript",
    "application/x-sh",
    "application/yaml",
    "application/x-yaml",
)

_TEXT_EXTENSIONS = {
    ".txt",
    ".md",
    ".markdown",
    ".csv",
    ".tsv",
    ".json",
    ".xml",
    ".html",
    ".htm",
    ".xhtml",
    ".yaml",
    ".yml",
    ".js",
    ".ts",
    ".py",
    ".sh",
    ".log",
    ".ini",
    ".cfg",
    ".toml",
    ".rst",
}


class PlainTextConverter(DocumentConverter):
    """Converts text-based files to Markdown verbatim with light normalisation."""

    @property
    def name(self) -> str:
        return "PlainTextConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = stream_info.extension or ""
        mime = stream_info.mimetype or ""
        if ext in _TEXT_EXTENSIONS:
            return True
        if mime.startswith(_TEXT_MIME_PREFIXES):
            return True
        # Fallback: sniff first bytes for printable text
        return self._looks_like_text(file_stream)

    @staticmethod
    def _looks_like_text(file_stream: BinaryIO) -> bool:
        cur = file_stream.tell()
        try:
            sample = file_stream.read(4096)
            if not sample:
                return False
            file_stream.seek(cur)
            # Count non-printable control chars (excluding common whitespace)
            text = sample.decode("utf-8", errors="ignore")
            control = re.findall(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", text)
            ratio = len(control) / max(len(text), 1)
            return ratio < 0.10
        except Exception:
            file_stream.seek(cur)
            return False

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **options: Any,
    ) -> ConversionResult:
        charset = stream_info.charset or "utf-8"
        try:
            content = file_stream.read().decode(charset, errors="replace")
        except LookupError:
            content = file_stream.read().decode("utf-8", errors="replace")

        # Normalise line endings and collapse excessive blank lines
        content = content.replace("\r\n", "\n").replace("\r", "\n")
        content = re.sub(r"\n{3,}", "\n\n", content)

        title = stream_info.filename or options.get("title")
        return ConversionResult(
            markdown=content.strip() + "\n" if content.strip() else "",
            title=title,
            source_format=stream_info.extension or stream_info.mimetype or "text",
            converter_used=self.name,
            metadata={"charset": charset},
        )

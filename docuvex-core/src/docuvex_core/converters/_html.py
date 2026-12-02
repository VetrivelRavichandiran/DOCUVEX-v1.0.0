# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""HTML converter using markdownify with structure preservation."""

from __future__ import annotations

import io
from typing import Any, BinaryIO, Optional

from bs4 import BeautifulSoup
from markdownify import markdownify as md

from .._base import ConversionResult, DocumentConverter
from .._stream_info import StreamInfo


# Elements we strip entirely (scripts, styles, etc.)
_STRIP_TAGS = {"script", "style", "noscript", "template", "svg", "head"}

# Attributes to preserve on links and images.
_KEEP_ATTRS = {"href", "src", "alt", "title", "class"}


class HtmlConverter(DocumentConverter):
    """Converts HTML documents to clean Markdown."""

    @property
    def name(self) -> str:
        return "HtmlConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        mime = (stream_info.mimetype or "").lower()
        ext = (stream_info.extension or "").lower()
        if mime in ("text/html", "application/xhtml+xml"):
            return True
        if ext in (".html", ".htm", ".xhtml"):
            return True
        # Sniff for HTML doctype/tag
        cur = file_stream.tell()
        try:
            sample = file_stream.read(1024).decode("utf-8", errors="ignore").lower()
            file_stream.seek(cur)
            return "<html" in sample or "<!doctype html" in sample or "<body" in sample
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
        raw = file_stream.read().decode(charset, errors="replace")

        soup = BeautifulSoup(raw, "html.parser")

        # Remove noise elements
        for tag in soup.find_all(list(_STRIP_TAGS)):
            tag.decompose()

        # Extract title
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else None
        if not title and stream_info.filename:
            title = stream_info.filename

        # Convert to Markdown with a conservative heading style
        markdown = md(
            str(soup),
            heading_style="ATX",
            bullets="-",
            strip=list(_STRIP_TAGS),
        )

        # Clean up excessive whitespace
        import re as _re
        markdown = _re.sub(r"\n{3,}", "\n\n", markdown).strip()

        return ConversionResult(
            markdown=markdown + "\n" if markdown else "",
            title=title,
            source_format="html",
            converter_used=self.name,
            metadata={
                "links": len(soup.find_all("a")),
                "images": len(soup.find_all("img")),
            },
        )

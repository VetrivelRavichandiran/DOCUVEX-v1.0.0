# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""XML converter producing readable Markdown."""

from __future__ import annotations

from typing import Any, BinaryIO

import defusedxml.ElementTree as ET

from .._base import ConversionResult, DocumentConverter
from .._exceptions import ConversionAttemptFailed
from .._stream_info import StreamInfo


class XmlConverter(DocumentConverter):
    """Converts XML documents to Markdown with structural representation."""

    @property
    def name(self) -> str:
        return "XmlConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext in (".xml", ".rss", ".atom", ".svg"):
            return True
        if "xml" in mime:
            return True
        return False

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **options: Any,
    ) -> ConversionResult:
        raw = file_stream.read().decode("utf-8", errors="replace")

        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            raise ConversionAttemptFailed(self.name, f"Invalid XML: {exc}") from exc

        lines: list[str] = []
        lines.append(f"# XML Document")
        lines.append("")
        lines.append(f"**Root element:** `{root.tag}`")
        lines.append("")

        # Walk the tree producing a readable outline
        self._walk(root, lines, depth=0, max_depth=6)

        return ConversionResult(
            markdown="\n".join(lines) + "\n",
            title=stream_info.filename,
            source_format="xml",
            converter_used=self.name,
            metadata={"root": root.tag},
        )

    @staticmethod
    def _walk(element: ET.Element, lines: list, depth: int, max_depth: int) -> None:
        if depth > max_depth:
            return

        tag = element.tag.split("}")[-1] if "}" in element.tag else element.tag
        text = (element.text or "").strip()

        heading_level = min(depth + 2, 6)
        lines.append(f"{'#' * heading_level} `{tag}`")

        # Attributes
        if element.attrib:
            attrs = ", ".join(f"{k}={v!r}" for k, v in element.attrib.items())
            lines.append(f"> Attributes: {attrs}")
            lines.append("")

        if text:
            lines.append(text)
            lines.append("")

        for child in element:
            XmlConverter._walk(child, lines, depth + 1, max_depth)

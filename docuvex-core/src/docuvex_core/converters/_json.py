# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""JSON converter producing readable Markdown."""

from __future__ import annotations

import json
from typing import Any, BinaryIO

from .._base import ConversionResult, DocumentConverter
from .._exceptions import ConversionAttemptFailed
from .._stream_info import StreamInfo


class JsonConverter(DocumentConverter):
    """Converts JSON files to Markdown with pretty-printed code blocks."""

    @property
    def name(self) -> str:
        return "JsonConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext == ".json":
            return True
        if "application/json" in mime:
            return True
        return False

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **options: Any,
    ) -> ConversionResult:
        charset = stream_info.charset or "utf-8"
        raw = file_stream.read().decode(charset, errors="replace")

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ConversionAttemptFailed(self.name, f"Invalid JSON: {exc}") from exc

        pretty = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)

        # Build a short summary of structure
        summary = self._describe(data, max_depth=2)

        markdown = f"```json\n{pretty}\n```\n"
        if summary:
            markdown = f"{summary}\n\n{markdown}"

        return ConversionResult(
            markdown=markdown,
            title=stream_info.filename,
            source_format="json",
            converter_used=self.name,
            metadata={"keys": list(data.keys()) if isinstance(data, dict) else None},
        )

    @staticmethod
    def _describe(data: Any, max_depth: int = 2, depth: int = 0) -> str:
        if depth > max_depth:
            return "..."
        if isinstance(data, dict):
            if not data:
                return "Empty object {}"
            items = list(data.items())[:10]
            lines = [f"**Object** with {len(data)} keys:", ""]
            for k, v in items:
                lines.append(f"- `{k}`: {JsonConverter._describe(v, max_depth, depth + 1)}")
            if len(data) > 10:
                lines.append(f"- … and {len(data) - 10} more")
            return "\n".join(lines)
        if isinstance(data, list):
            if not data:
                return "Empty array []"
            sample = data[0] if data else None
            return f"Array of {len(data)} items (first: {JsonConverter._describe(sample, max_depth, depth + 1)})"
        return repr(data)

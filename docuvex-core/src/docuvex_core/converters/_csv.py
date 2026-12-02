# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""CSV converter producing Markdown tables."""

from __future__ import annotations

import csv
import io
from typing import Any, BinaryIO

from .._base import ConversionResult, DocumentConverter
from .._stream_info import StreamInfo


class CsvConverter(DocumentConverter):
    """Converts CSV files to Markdown tables."""

    @property
    def name(self) -> str:
        return "CsvConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext == ".csv":
            return True
        if "text/csv" in mime or "application/csv" in mime:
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

        # Detect dialect
        try:
            sample = raw[:8192]
            dialect = csv.Sniffer().sniff(sample)
        except csv.Error:
            dialect = csv.excel

        rows = list(csv.reader(io.StringIO(raw), dialect=dialect))
        if not rows:
            return ConversionResult(
                markdown="",
                title=stream_info.filename,
                source_format="csv",
                converter_used=self.name,
                metadata={"rows": 0},
            )

        has_header = True
        header = rows[0]
        data = rows[1:]

        lines: list[str] = []
        if has_header:
            lines.append("| " + " | ".join(self._escape(h) for h in header) + " |")
            lines.append("| " + " | ".join("---" for _ in header) + " |")
        for row in data:
            lines.append("| " + " | ".join(self._escape(c) for c in row) + " |")

        return ConversionResult(
            markdown="\n".join(lines) + "\n",
            title=stream_info.filename,
            source_format="csv",
            converter_used=self.name,
            metadata={"rows": len(data), "columns": len(header)},
        )

    @staticmethod
    def _escape(value: Any) -> str:
        text = str(value or "").replace("|", "\\|").replace("\n", " ").replace("\r", "")
        return text.strip()

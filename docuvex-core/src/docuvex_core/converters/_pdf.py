# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""PDF converter using pdfplumber with layout preservation."""

from __future__ import annotations

from typing import Any, BinaryIO

from .._base import ConversionResult, DocumentConverter
from .._exceptions import ConversionAttemptFailed, MissingDependencyError
from .._stream_info import StreamInfo


class PdfConverter(DocumentConverter):
    """Converts PDF files to Markdown, extracting text, tables, and headings."""

    @property
    def name(self) -> str:
        return "PdfConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext == ".pdf":
            return True
        if "pdf" in mime:
            return True
        # Sniff PDF magic bytes
        cur = file_stream.tell()
        try:
            header = file_stream.read(5)
            file_stream.seek(cur)
            return header == b"%PDF-"
        except Exception:
            file_stream.seek(cur)
            return False

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **options: Any,
    ) -> ConversionResult:
        try:
            import pdfplumber
        except ImportError as exc:
            from .._exceptions import MissingDependencyError
            raise MissingDependencyError("pdf", "pdfplumber") from exc

        try:
            file_stream.seek(0)
            with pdfplumber.open(file_stream) as pdf:
                pages = len(pdf.pages)
                lines: list[str] = []
                total_tables = 0

                for i, page in enumerate(pdf.pages, start=1):
                    page_text = page.extract_text() or ""
                    tables = page.extract_tables() or []
                    total_tables += len(tables)

                    if pages > 1:
                        lines.append(f"<!-- page {i} -->")
                        lines.append("")

                    if page_text.strip():
                        lines.append(self._normalise_text(page_text))
                        lines.append("")

                    for table in tables:
                        lines.extend(self._table_to_markdown(table))
                        lines.append("")

                metadata = pdf.metadata or {}
                title = (
                    stream_info.filename
                    or metadata.get("Title")
                    or metadata.get("Author")
                )

                markdown = "\n".join(lines).strip()
                markdown = self._collapse_whitespace(markdown)

                return ConversionResult(
                    markdown=markdown + "\n" if markdown else "",
                    title=title,
                    source_format="pdf",
                    converter_used=self.name,
                    metadata={
                        "pages": pages,
                        "tables": total_tables,
                        "author": metadata.get("Author"),
                        "subject": metadata.get("Subject"),
                    },
                )
        except Exception as exc:
            raise ConversionAttemptFailed(self.name, f"PDF extraction failed: {exc}") from exc

    @staticmethod
    def _normalise_text(text: str) -> str:
        import re
        text = text.replace("\t", "    ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    @staticmethod
    def _collapse_whitespace(text: str) -> str:
        import re
        return re.sub(r"\n{3,}", "\n\n", text)

    @staticmethod
    def _table_to_markdown(table: list) -> list[str]:
        if not table or not table[0]:
            return []
        lines: list[str] = []
        header = table[0]
        lines.append("| " + " | ".join(PdfConverter._cell(c) for c in header) + " |")
        lines.append("| " + " | ".join("---" for _ in header) + " |")
        for row in table[1:]:
            lines.append("| " + " | ".join(PdfConverter._cell(c) for c in row) + " |")
        return lines

    @staticmethod
    def _cell(value: Any) -> str:
        return str(value or "").replace("|", "\\|").replace("\n", " ").strip()

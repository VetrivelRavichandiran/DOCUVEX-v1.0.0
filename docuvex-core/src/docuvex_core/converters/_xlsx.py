# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Excel (.xlsx) converter producing Markdown tables per sheet."""

from __future__ import annotations

from typing import Any, BinaryIO

from .._base import ConversionResult, DocumentConverter
from .._exceptions import ConversionAttemptFailed, MissingDependencyError
from .._stream_info import StreamInfo


class XlsxConverter(DocumentConverter):
    """Converts Excel workbooks to Markdown tables, one per sheet."""

    @property
    def name(self) -> str:
        return "XlsxConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext == ".xlsx":
            return True
        if "spreadsheetml" in mime:
            return True
        cur = file_stream.tell()
        try:
            import zipfile
            file_stream.seek(0)
            with zipfile.ZipFile(file_stream) as zf:
                return "xl/workbook.xml" in zf.namelist()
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
            import openpyxl
        except ImportError as exc:
            from .._exceptions import MissingDependencyError
            raise MissingDependencyError("xlsx", "openpyxl") from exc

        try:
            file_stream.seek(0)
            wb = openpyxl.load_workbook(file_stream, read_only=True, data_only=True)

            lines: list[str] = []
            sheet_summaries: list[str] = []

            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                rows = list(ws.iter_rows(values_only=True))
                if not rows:
                    continue

                sheet_lines = self._rows_to_markdown(rows)
                lines.append(f"### Sheet: {sheet_name}")
                lines.append("")
                lines.extend(sheet_lines)
                lines.append("")

                non_empty = sum(1 for r in rows if any(c is not None for c in r))
                ncols = max((len(r) for r in rows), default=0)
                sheet_summaries.append(f"- **{sheet_name}**: {non_empty} rows × {ncols} cols")

            markdown = "\n".join(lines).strip()
            title = stream_info.filename

            summary = f"**Sheets:** {len(wb.sheetnames)}\n\n" + "\n".join(sheet_summaries)

            return ConversionResult(
                markdown=summary + "\n\n" + markdown + "\n" if markdown else summary,
                title=title,
                source_format="xlsx",
                converter_used=self.name,
                metadata={
                    "sheets": len(wb.sheetnames),
                    "sheet_names": wb.sheetnames,
                },
            )
        except Exception as exc:
            raise ConversionAttemptFailed(self.name, f"XLSX conversion failed: {exc}") from exc

    @staticmethod
    def _rows_to_markdown(rows: list) -> list[str]:
        if not rows:
            return []
        # Use first row as header if it looks like headers
        header = rows[0]
        data = rows[1:]

        out: list[str] = []
        out.append("| " + " | ".join(XlsxConverter._cell(c) for c in header) + " |")
        out.append("| " + " | ".join("---" for _ in header) + " |")
        for row in data:
            # Skip fully empty rows
            if all(c is None or str(c).strip() == "" for c in row):
                continue
            out.append("| " + " | ".join(XlsxConverter._cell(c) for c in row) + " |")
        return out

    @staticmethod
    def _cell(value: Any) -> str:
        if value is None:
            return ""
        text = str(value).replace("|", "\\|").replace("\n", " ").replace("\r", "")
        return text.strip()

# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""ZIP converter that iterates over archive contents."""

from __future__ import annotations

import io
import zipfile
from typing import Any, BinaryIO

from .._base import ConversionResult, DocumentConverter
from .._exceptions import ConversionAttemptFailed
from .._stream_info import StreamInfo


class ZipConverter(DocumentConverter):
    """Converts ZIP archives by converting each contained file and concatenating."""

    def __init__(self, converter: Any) -> None:
        """Args:
        converter: The parent DOCUVEX engine used to convert individual entries.
        """
        self._converter = converter

    @property
    def name(self) -> str:
        return "ZipConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext == ".zip":
            return True
        if "zip" in mime:
            return True
        cur = file_stream.tell()
        try:
            file_stream.seek(0)
            return zipfile.is_zipfile(file_stream)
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
        file_stream.seek(0)
        try:
            with zipfile.ZipFile(file_stream) as zf:
                names = [n for n in zf.namelist() if not n.endswith("/")]
                parts: list[str] = []
                errors: list[str] = []

                for name in names:
                    parts.append(f"## {name}")
                    parts.append("")
                    try:
                        with zf.open(name) as entry:
                            content = entry.read()
                        stream = io.BytesIO(content)
                        sub_info = StreamInfo(
                            extension=self._guess_ext(name),
                            filename=name,
                        )
                        result = self._converter.convert_stream(stream, stream_info=sub_info)
                        parts.append(result.markdown)
                    except Exception as exc:
                        parts.append(f"> _Could not convert: {exc}_")
                        errors.append(f"{name}: {exc}")
                    parts.append("")

                title = stream_info.filename or "ZIP Archive"
                metadata = {
                    "entries": len(names),
                    "conversion_errors": len(errors),
                }
                if errors:
                    metadata["error_details"] = errors

                return ConversionResult(
                    markdown="\n".join(parts).strip() + "\n",
                    title=title,
                    source_format="zip",
                    converter_used=self.name,
                    metadata=metadata,
                )
        except zipfile.BadZipFile as exc:
            from .._exceptions import ConversionAttemptFailed
            raise ConversionAttemptFailed(self.name, "Not a valid ZIP file") from exc

    @staticmethod
    def _guess_ext(name: str) -> str:
        if "." in name:
            return "." + name.rsplit(".", 1)[-1].lower()
        return ""

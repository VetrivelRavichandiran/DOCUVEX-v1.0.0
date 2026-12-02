# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Image converter extracting EXIF metadata and optional LLM captioning."""

from __future__ import annotations

import io
from typing import Any, BinaryIO, Optional

from .._base import ConversionResult, DocumentConverter
from .._stream_info import StreamInfo

_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif", ".webp"}
_IMAGE_MIMES = {"image/jpeg", "image/png", "image/gif", "image/bmp", "image/tiff", "image/webp"}


class ImageConverter(DocumentConverter):
    """Extracts EXIF metadata from images and optionally generates captions via LLM."""

    def __init__(
        self,
        *,
        llm_client: Any = None,
        llm_model: Optional[str] = None,
        llm_prompt: Optional[str] = None,
    ) -> None:
        self._llm_client = llm_client
        self._llm_model = llm_model
        self._llm_prompt = llm_prompt or "Describe this image in detail for documentation purposes."

    @property
    def name(self) -> str:
        return "ImageConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        ext = (stream_info.extension or "").lower()
        mime = (stream_info.mimetype or "").lower()
        if ext in _IMAGE_EXTS:
            return True
        if mime in _IMAGE_MIMES:
            return True
        # Sniff magic bytes
        cur = file_stream.tell()
        try:
            header = file_stream.read(12)
            file_stream.seek(cur)
            signatures = {
                b"\xff\xd8\xff": "jpeg",
                b"\x89PNG\r\n\x1a\n": "png",
                b"GIF87a": "gif",
                b"GIF89a": "gif",
                b"BM": "bmp",
                b"RIFF": "webp",  # RIFF....WEBP
            }
            for sig, _fmt in signatures.items():
                if header.startswith(sig):
                    return True
            return False
        except Exception:
            file_stream.seek(cur)
            return False

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **options: Any,
    ) -> ConversionResult:
        file_stream.seek(0)
        data = file_stream.read()

        metadata: dict[str, Any] = {}
        lines: list[str] = []

        # Extract EXIF/metadata
        exif = self._extract_metadata(data, stream_info)
        if exif:
            metadata.update(exif)
            lines.append("## Metadata")
            lines.append("")
            for k, v in exif.items():
                lines.append(f"- **{k}**: {v}")
            lines.append("")

        # Optional LLM caption
        caption = self._caption(data, stream_info)
        if caption:
            lines.append("## Description")
            lines.append("")
            lines.append(caption)
            lines.append("")

        title = stream_info.filename
        markdown = "\n".join(lines).strip()
        if not markdown:
            markdown = f"Image: {title or 'unknown'}\n"

        return ConversionResult(
            markdown=markdown + "\n",
            title=title,
            source_format=stream_info.extension or "image",
            converter_used=self.name,
            metadata=metadata,
        )

    def _extract_metadata(self, data: bytes, stream_info: StreamInfo) -> dict[str, Any]:
        meta: dict[str, Any] = {}
        try:
            from PIL import Image
            from PIL.ExifTags import TAGS
        except ImportError:
            return meta

        try:
            img = Image.open(io.BytesIO(data))
            meta["format"] = img.format
            meta["mode"] = img.mode
            meta["dimensions"] = f"{img.width} × {img.height} px"
            exif = img._getexif()
            if exif:
                for tag_id, value in exif.items():
                    tag = TAGS.get(tag_id, tag_id)
                    if isinstance(value, bytes):
                        continue
                    if isinstance(value, tuple):
                        continue
                    meta[str(tag)] = value
        except Exception:
            pass
        return meta

    def _caption(self, data: bytes, stream_info: StreamInfo) -> Optional[str]:
        if not self._llm_client or not self._llm_model:
            return None
        try:
            import base64
            mime = stream_info.mimetype or "image/jpeg"
            b64 = base64.b64encode(data).decode("ascii")
            response = self._llm_client.chat.completions.create(
                model=self._llm_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": self._llm_prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:{mime};base64,{b64}"},
                            },
                        ],
                    }
                ],
            )
            return response.choices[0].message.content
        except Exception:
            return None

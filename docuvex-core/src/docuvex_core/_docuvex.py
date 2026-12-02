# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""The DOCUVEX conversion engine — orchestrates format detection and conversion."""

from __future__ import annotations

import dataclasses
import io
import logging
import mimetypes
import time
from pathlib import Path
from typing import Any, BinaryIO, List, Optional, Union

import requests

from ._base import ConversionResult, DocumentConverter
from ._exceptions import (
    ConversionAttemptFailed,
    ConversionError,
    DocuvexError,
    UnsupportedFormatError,
)
from ._stream_info import StreamInfo
from ._uri_utils import file_uri_to_path, guess_extension, validate_uri
from .converters import (
    CsvConverter,
    DocxConverter,
    HtmlConverter,
    ImageConverter,
    JsonConverter,
    PdfConverter,
    PlainTextConverter,
    PptxConverter,
    XlsxConverter,
    XmlConverter,
    YouTubeConverter,
    ZipConverter,
)

logger = logging.getLogger("docuvex_core")

# Priority tiers: lower = tried first (more generic), higher = tried first (more specific).
PRIORITY_GENERIC = 10.0
PRIORITY_SPECIFIC = 0.0


@dataclasses.dataclass(kw_only=True, frozen=True)
class ConverterRegistration:
    """A converter paired with its priority and optional format claims."""

    converter: DocumentConverter
    priority: float
    formats: tuple[str, ...] = ()


class Docuvex:
    """High-fidelity document-to-Markdown converter.

    DOCUVEX detects the input format (by extension, MIME type, magic bytes, or
    URL pattern), selects the best matching converter, and produces clean
    Markdown suitable for LLM pipelines or human consumption.

    Example:
        >>> from docuvex_core import Docuvex
        >>> engine = Docuvex()
        >>> result = engine.convert_local("report.pdf")
        >>> print(result.markdown)
    """

    def __init__(
        self,
        *,
        enable_builtins: Optional[bool] = None,
        llm_client: Any = None,
        llm_model: Optional[str] = None,
        llm_prompt: Optional[str] = None,
        allow_remote: bool = True,
    ) -> None:
        self._converters: List[ConverterRegistration] = []
        self._allow_remote = allow_remote
        self._requests_session = requests.Session()
        self._requests_session.headers.update(
            {
                "Accept": "text/markdown, text/html;q=0.9, text/plain;q=0.8, */*;q=0.1",
                "User-Agent": "DOCUVEX/1.0",
            }
        )
        self._llm_client = llm_client
        self._llm_model = llm_model
        self._llm_prompt = llm_prompt

        if enable_builtins is None or enable_builtins:
            self._register_builtins()

    def _register_builtins(self) -> None:
        """Register all built-in converters in priority order.

        Lower priority numbers are tried first. Specific converters are
        registered with low numbers; generic catch-alls last.
        """
        image_conv = ImageConverter(
            llm_client=self._llm_client,
            llm_model=self._llm_model,
            llm_prompt=self._llm_prompt,
        )

        # Most specific converters first (lowest priority number)
        self.register(YouTubeConverter(), PRIORITY_SPECIFIC + 0.1)
        self.register(DocxConverter(), PRIORITY_SPECIFIC + 0.2)
        self.register(PptxConverter(), PRIORITY_SPECIFIC + 0.2)
        self.register(XlsxConverter(), PRIORITY_SPECIFIC + 0.2)
        self.register(PdfConverter(), PRIORITY_SPECIFIC + 0.2)
        self.register(image_conv, PRIORITY_SPECIFIC + 0.3)
        self.register(CsvConverter(), PRIORITY_SPECIFIC + 0.4)
        self.register(JsonConverter(), PRIORITY_SPECIFIC + 0.4)
        self.register(XmlConverter(), PRIORITY_SPECIFIC + 0.4)
        self.register(HtmlConverter(), PRIORITY_SPECIFIC + 0.5)

        # Generic catch-alls (highest priority number, tried last)
        self.register(ZipConverter(self), PRIORITY_GENERIC - 0.1)
        self.register(PlainTextConverter(), PRIORITY_GENERIC)

    def register(
        self,
        converter: DocumentConverter,
        priority: float = PRIORITY_SPECIFIC,
        formats: tuple[str, ...] = (),
    ) -> None:
        """Register a converter with a priority (lower tried first)."""
        self._converters.append(
            ConverterRegistration(converter=converter, priority=priority, formats=formats)
        )
        # Keep sorted so lowest priority number is first
        self._converters.sort(key=lambda r: r.priority)
        logger.debug("Registered converter %s (priority %s)", converter.name, priority)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def convert(
        self,
        source: Union[str, Path, BinaryIO, requests.Response],
        *,
        stream_info: Optional[StreamInfo] = None,
        **kwargs: Any,
    ) -> ConversionResult:
        """Convert a document from any supported source.

        Args:
            source: A local path, URL, file-like object, or requests.Response.
            stream_info: Optional metadata hints (extension, mimetype, charset).
            **kwargs: Extra options forwarded to converters.

        Returns:
            ConversionResult with markdown content and metadata.
        """
        if isinstance(source, (str, Path)):
            return self.convert_local(str(source), stream_info=stream_info, **kwargs)
        if isinstance(source, requests.Response):
            return self.convert_response(source, stream_info=stream_info, **kwargs)
        if hasattr(source, "read"):
            return self.convert_stream(source, stream_info=stream_info, **kwargs)
        raise UnsupportedFormatError(f"Unsupported source type: {type(source)}")

    def convert_local(
        self,
        path: str,
        *,
        stream_info: Optional[StreamInfo] = None,
        **kwargs: Any,
    ) -> ConversionResult:
        """Convert a local file by path."""
        p = Path(file_uri_to_path(str(path)))
        if not p.is_file():
            raise UnsupportedFormatError(f"File not found: {p}")

        hints = {
            "extension": guess_extension(str(p)),
            "filename": p.name,
        }
        mime, _ = mimetypes.guess_type(str(p))
        if mime:
            hints["mimetype"] = mime

        base = stream_info or StreamInfo()
        merged = StreamInfo(
            extension=base.extension or hints.get("extension"),
            mimetype=base.mimetype or hints.get("mimetype"),
            charset=base.charset,
            filename=base.filename or hints.get("filename"),
            url=base.url,
            extra=base.extra,
        )

        with p.open("rb") as f:
            return self.convert_stream(f, stream_info=merged, **kwargs)

    def convert_stream(
        self,
        file_stream: BinaryIO,
        *,
        stream_info: Optional[StreamInfo] = None,
        **kwargs: Any,
    ) -> ConversionResult:
        """Convert an open binary stream."""
        info = stream_info or StreamInfo()
        file_stream.seek(0)

        candidates = self._select_converters(info)
        failures: dict[str, str] = {}

        for reg in candidates:
            conv = reg.converter
            try:
                if not conv.accepts(file_stream, info):
                    continue
                start = time.perf_counter()
                file_stream.seek(0)
                result = conv.convert(file_stream, info, **kwargs)
                result.converter_used = conv.name
                result.source_format = result.source_format or info.extension
                duration = (time.perf_counter() - start) * 1000
                logger.info("Converted with %s in %.1fms", conv.name, duration)
                return result
            except ConversionAttemptFailed as exc:
                failures[conv.name] = exc.reason
                logger.debug("Converter %s rejected: %s", conv.name, exc.reason)
            except MissingDependencyError:
                raise
            except Exception as exc:
                failures[conv.name] = str(exc)
                logger.debug("Converter %s error: %s", conv.name, exc)

        raise ConversionError(
            f"Could not convert document. Tried {len(candidates)} converters.",
            failures=failures,
        )

    def convert_response(
        self,
        response: requests.Response,
        *,
        stream_info: Optional[StreamInfo] = None,
        **kwargs: Any,
    ) -> ConversionResult:
        """Convert a fetched HTTP response."""
        content_type = response.headers.get("Content-Type", "")
        mime = content_type.split(";")[0].strip().lower()

        url = response.url
        ext = guess_extension(url)

        base = stream_info or StreamInfo()
        info = StreamInfo(
            extension=base.extension or ext,
            mimetype=base.mimetype or mime,
            charset=base.charset,
            filename=base.filename,
            url=url,
            extra=base.extra,
        )

        return self.convert_stream(
            io.BytesIO(response.content), stream_info=info, **kwargs
        )

    def convert_url(
        self,
        url: str,
        *,
        stream_info: Optional[StreamInfo] = None,
        **kwargs: Any,
    ) -> ConversionResult:
        """Fetch a URL and convert its content."""
        validate_uri(url, allow_remote=self._allow_remote)
        response = self._requests_session.get(url, timeout=30)
        response.raise_for_status()
        base = stream_info or StreamInfo()
        merged = StreamInfo(
            extension=base.extension or guess_extension(url),
            mimetype=base.mimetype,
            charset=base.charset,
            filename=base.filename,
            url=url,
            extra=base.extra,
        )
        return self.convert_response(response, stream_info=merged, **kwargs)

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _select_converters(self, info: StreamInfo) -> List[ConverterRegistration]:
        """Return converters sorted by specificity for the given stream info."""
        # Prefer converters that explicitly claim the detected format
        ext = (info.extension or "").lower()
        mime = (info.mimetype or "").lower()
        url = (info.url or "").lower()

        def specificity(reg: ConverterRegistration) -> int:
            score = 0
            if reg.formats and (ext in reg.formats or mime in reg.formats):
                score += 100
            if reg.converter.name == "YouTubeConverter" and "youtube" in url:
                score += 100
            return score

        ranked = sorted(
            self._converters,
            key=lambda r: (-specificity(r), r.priority),
        )
        return ranked

    def list_converters(self) -> list[dict]:
        """Return metadata about registered converters."""
        return [
            {
                "name": r.converter.name,
                "priority": r.priority,
                "formats": list(r.formats),
            }
            for r in self._converters
        ]

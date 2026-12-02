# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Base classes for the conversion engine."""

from __future__ import annotations

import io
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, BinaryIO, Optional


@dataclass
class ConversionResult:
    """Result of converting a document to Markdown.

    Attributes:
        markdown: The converted Markdown content.
        title: Optional extracted title.
        source_format: Detected or hinted input format.
        converter_used: Name of the converter that produced the result.
        metadata: Additional extraction metadata (author, page count, etc.).
        warnings: Non-fatal issues encountered during conversion.
    """

    markdown: str
    title: Optional[str] = None
    source_format: Optional[str] = None
    converter_used: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    @property
    def text_content(self) -> str:
        """Alias for markdown (backward compatibility)."""
        return self.markdown

    def __str__(self) -> str:
        return self.markdown


class DocumentConverter(ABC):
    """Abstract base for all document converters.

    Each converter declares which formats it accepts and how to convert them.
    The ``accepts`` check is cheap (mimetype/extension based); ``convert`` does
    the heavy lifting. Signatures are aligned so an ``accepts`` decision always
    precedes a compatible ``convert`` call.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable converter identifier."""
        ...

    @abstractmethod
    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo) -> bool:
        """Return True if this converter can handle the given stream.

        Must not consume the stream permanently; if bytes are read for
        detection, the position must be reset before returning.
        """
        ...

    @abstractmethod
    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **options: Any,
    ) -> ConversionResult:
        """Convert the document to Markdown.

        Raises:
            ConversionAttemptFailed: If conversion fails for a recoverable reason.
            MissingDependencyError: If an optional dependency is missing.
        """
        ...

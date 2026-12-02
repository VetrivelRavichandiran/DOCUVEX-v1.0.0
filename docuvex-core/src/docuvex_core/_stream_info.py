# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Stream metadata passed to converters."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class StreamInfo:
    """Metadata describing an input stream to aid format detection.

    Attributes:
        extension: File extension hint (e.g. '.pdf'), normalised to lowercase.
        mimetype: MIME type hint (e.g. 'application/pdf').
        charset: Character set hint for text streams (e.g. 'utf-8').
        filename: Original filename when available.
        url: Source URL when the stream came from a remote resource.
        extra: Arbitrary additional hints.
    """

    extension: Optional[str] = None
    mimetype: Optional[str] = None
    charset: Optional[str] = None
    filename: Optional[str] = None
    url: Optional[str] = None
    extra: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.extension is not None:
            ext = self.extension.strip().lower()
            self.extension = ext if ext.startswith(".") else f".{ext}"
        if self.mimetype is not None:
            self.mimetype = self.mimetype.strip().lower()
        if self.charset is not None:
            self.charset = self.charset.strip().lower()

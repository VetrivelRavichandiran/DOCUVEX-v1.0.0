# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT

from .__about__ import __version__
from ._docuvex import Docuvex
from ._base import ConversionResult, DocumentConverter
from ._exceptions import (
    DocuvexError,
    ConversionError,
    UnsupportedFormatError,
    MissingDependencyError,
    ConversionAttemptFailed,
)
from ._stream_info import StreamInfo

__all__ = [
    "__version__",
    "Docuvex",
    "ConversionResult",
    "DocumentConverter",
    "DocuvexError",
    "ConversionError",
    "UnsupportedFormatError",
    "MissingDependencyError",
    "ConversionAttemptFailed",
    "StreamInfo",
]

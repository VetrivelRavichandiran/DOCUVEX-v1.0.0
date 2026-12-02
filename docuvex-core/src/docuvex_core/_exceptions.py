# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Custom exception hierarchy for DOCUVEX conversion errors."""

from dataclasses import dataclass
from typing import Optional


class DocuvexError(Exception):
    """Base exception for all DOCUVEX errors."""


class ConversionAttemptFailed(DocuvexError):
    """A single converter failed to handle a document."""

    def __init__(
        self,
        converter_name: str,
        reason: str,
        original: Optional[Exception] = None,
    ) -> None:
        self.converter_name = converter_name
        self.reason = reason
        self.original = original
        super().__init__(f"Converter '{converter_name}' failed: {reason}")


class ConversionError(DocuvexError):
    """The document could not be converted by any available converter."""

    def __init__(self, message: str, failures: Optional[dict] = None) -> None:
        self.failures = failures or {}
        super().__init__(message)


class UnsupportedFormatError(DocuvexError):
    """The file format is not supported."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class MissingDependencyError(DocuvexError):
    """A required optional dependency is not installed."""

    def __init__(self, feature: str, package: str) -> None:
        self.feature = feature
        self.package = package
        super().__init__(
            f"Feature '{feature}' requires the '{package}' package. "
            f"Install it with: pip install docuvex-core[{feature}]"
        )


@dataclass
class ConversionOutcome:
    """Record of a single conversion attempt for diagnostics."""

    converter: str
    success: bool
    error: Optional[str] = None
    duration_ms: float = 0.0

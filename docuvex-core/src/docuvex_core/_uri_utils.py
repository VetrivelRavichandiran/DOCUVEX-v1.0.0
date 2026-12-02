# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""URI and path utilities with security hardening."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Optional
from urllib.parse import unquote, urlparse

from ._exceptions import UnsupportedFormatError

# Private/reserved network ranges that must never be fetched.
_PRIVATE_HOST_PATTERNS = [
    re.compile(r"^127\."),
    re.compile(r"^10\."),
    re.compile(r"^192\.168\."),
    re.compile(r"^169\.254\."),
    re.compile(r"^\[?::1\]?$", re.IGNORECASE),
    re.compile(r"^\[?fe80:", re.IGNORECASE),
    re.compile(r"^localhost$", re.IGNORECASE),
    re.compile(r"^0\.0\.0\.0$"),
]

# Schemes we allow for remote fetching.
_ALLOWED_SCHEMES = {"http", "https", "file", "data"}


def is_private_host(host: Optional[str]) -> bool:
    """Return True if the host resolves to a private/loopback address."""
    if not host:
        return True
    return any(p.match(host) for p in _PRIVATE_HOST_PATTERNS)


def validate_uri(uri: str, *, allow_remote: bool = True) -> str:
    """Validate a URI and return its normalised form.

    Raises:
        UnsupportedFormatError: If the scheme is disallowed or the host is private.
    """
    if not uri or not isinstance(uri, str):
        raise UnsupportedFormatError("URI must be a non-empty string")

    parsed = urlparse(uri)
    scheme = (parsed.scheme or "").lower()

    if scheme == "":
        # Bare path — treat as local file
        return uri

    if scheme not in _ALLOWED_SCHEMES:
        raise UnsupportedFormatError(
            f"Unsupported URI scheme '{scheme}'. Allowed: {', '.join(sorted(_ALLOWED_SCHEMES))}"
        )

    if scheme in ("http", "https") and not allow_remote:
        raise UnsupportedFormatError("Remote fetching is disabled in this configuration")

    if scheme in ("http", "https"):
        host = parsed.hostname
        if is_private_host(host):
            raise UnsupportedFormatError(
                f"Access to private/loopback host '{host}' is blocked for security"
            )

    return uri


def file_uri_to_path(uri: str) -> str:
    """Convert a file:// URI to a local filesystem path."""
    if uri.startswith("file://"):
        path = uri[7:]
        # Handle file://localhost/... variant
        if path.startswith("localhost/"):
            path = path[10:]
        return unquote(path)
    return uri


def guess_extension(path: str) -> Optional[str]:
    """Extract a lowercase extension from a path or URL."""
    parsed = urlparse(path)
    name = os.path.basename(parsed.path) or ""
    if "." in name:
        return "." + name.rsplit(".", 1)[-1].lower()
    return None


def resolve_local_path(source: str) -> Path:
    """Resolve a local file path, raising a clear error if it does not exist."""
    path = Path(file_uri_to_path(source))
    if not path.is_file():
        raise UnsupportedFormatError(f"File not found: {path}")
    if not path.accessible():
        raise UnsupportedFormatError(f"File not readable: {path}")
    return path

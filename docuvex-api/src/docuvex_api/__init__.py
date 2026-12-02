# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""DOCUVEX API — REST server for document conversion.

Run with:
    uvicorn docuvex_api:app --host 0.0.0.0 --port 8000
"""

from .__about__ import __version__
from .app import app, create_app
from .core.config import Settings, get_settings

__all__ = ["__version__", "app", "create_app", "Settings", "get_settings"]

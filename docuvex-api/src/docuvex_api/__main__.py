# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Entry point for running DOCUVEX API via `python -m docuvex_api`."""

import uvicorn
from .core.config import get_settings
from .app import create_app

settings = get_settings()
app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        "docuvex_api:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )

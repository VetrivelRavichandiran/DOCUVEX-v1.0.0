# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""DOCUVEX FastAPI application factory."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import Settings, get_settings
from .routers import convert, system
from .services.engine import handle_job
from .services.queue import init_queue

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("docuvex_api")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Start the job queue on startup and shut it down on exit."""
    settings = get_settings()
    queue = init_queue(settings, handle_job)
    queue.start()
    logger.info(
        "DOCUVEX API %s started on %s:%s (remote=%s, llm=%s)",
        settings.app_version,
        settings.host,
        settings.port,
        settings.allow_remote,
        settings.llm_model,
    )
    yield
    queue.stop()
    logger.info("DOCUVEX API shut down")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    _settings = settings or get_settings()

    app = FastAPI(
        title=_settings.app_name,
        version=_settings.app_version,
        description=(
            "DOCUVEX converts documents (PDF, DOCX, PPTX, XLSX, images, HTML, "
            "and more) into clean Markdown for LLM pipelines and human consumption."
        ),
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(system.router)
    app.include_router(convert.router)

    @app.get("/", tags=["system"])
    async def root() -> dict:
        return {
            "name": _settings.app_name,
            "version": _settings.app_version,
            "docs": "/docs",
            "health": "/health",
            "convert": {
                "upload": "POST /convert/upload",
                "url": "POST /convert/url",
                "text": "POST /convert/text",
                "jobs": "GET /convert/jobs",
                "converters": "GET /convert/converters",
            },
        }

    return app


# Default app instance for uvicorn
app = create_app()

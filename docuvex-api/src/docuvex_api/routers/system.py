# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Health and stats endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from ..core.config import Settings, get_settings
from ..schemas import HealthResponse, StatsResponse
from ..services.engine import get_engine
from ..services.queue import get_queue

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
async def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    engine = get_engine(settings)
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        converters=len(engine.list_converters()),
        uptime_seconds=round(get_queue().uptime(), 1),
    )


@router.get("/stats", response_model=StatsResponse)
async def stats() -> StatsResponse:
    s = get_queue().stats()
    return StatsResponse(
        total_jobs=s.get("total", 0),
        completed=s.get("completed", 0),
        failed=s.get("failed", 0),
        queued=s.get("queued", 0),
        processing=s.get("processing", 0),
    )

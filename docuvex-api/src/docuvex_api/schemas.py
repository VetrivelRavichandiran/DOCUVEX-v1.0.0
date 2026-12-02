# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Pydantic schemas for API request/response validation."""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ConversionRequest(BaseModel):
    """Request to convert a file by URL."""

    source_type: str = Field(
        ...,
        description="One of: 'url', 'text'",
        pattern="^(url|text)$",
    )
    source: str = Field(..., description="URL or text content to convert")
    options: Dict[str, Any] = Field(default_factory=dict)


class ConversionResponse(BaseModel):
    """Immediate conversion result (small inputs only)."""

    markdown: str
    title: Optional[str] = None
    source_format: Optional[str] = None
    converter_used: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    warnings: List[str] = Field(default_factory=list)
    duration_ms: float


class JobCreate(BaseModel):
    """Create an async conversion job."""

    filename: Optional[str] = None
    content_type: Optional[str] = None


class JobInfo(BaseModel):
    """Status and metadata for a conversion job."""

    id: str
    status: JobStatus
    filename: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    source_format: Optional[str] = None
    converter_used: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    warnings: List[str] = Field(default_factory=list)
    error: Optional[str] = None
    output_path: Optional[str] = None


class JobResult(BaseModel):
    """Full result of a completed job."""

    job: JobInfo
    markdown: Optional[str] = None
    output_url: Optional[str] = None


class HealthResponse(BaseModel):
    """Service health check."""

    status: str
    version: str
    converters: int
    uptime_seconds: float


class StatsResponse(BaseModel):
    """Conversion statistics."""

    total_jobs: int
    completed: int
    failed: int
    queued: int
    processing: int


class BatchJobInfo(BaseModel):
    """A single job within a batch conversion."""

    id: str
    filename: Optional[str] = None
    status: JobStatus
    error: Optional[str] = None


class BatchResponse(BaseModel):
    """Response from a batch conversion request."""

    batch_id: str
    jobs: list[BatchJobInfo]
    total: int

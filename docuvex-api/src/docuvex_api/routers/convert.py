# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Conversion endpoints — upload, URL, text, and job management."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from ..core.config import Settings, get_settings
from ..schemas import (
    ConversionRequest,
    ConversionResponse,
    JobCreate,
    JobInfo,
    JobResult,
    JobStatus,
)
from ..services.engine import convert_text, convert_url, get_engine, handle_job
from ..services.queue import get_queue

router = APIRouter(prefix="/convert", tags=["conversion"])


def _ensure_dirs(settings: Settings) -> None:
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.output_dir).mkdir(parents=True, exist_ok=True)


@router.post("/upload", response_model=JobInfo)
async def upload_file(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
) -> JobInfo:
    """Upload a file for asynchronous conversion. Returns a job handle."""
    _ensure_dirs(settings)

    # Validate size
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if size > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size} bytes). Max {max_bytes} bytes.",
        )

    # Determine extension from filename or content-type for format detection
    ext = ""
    if file.filename and "." in file.filename:
        ext = "." + file.filename.rsplit(".", 1)[-1].lower()
    elif file.content_type:
        from docuvex_core._uri_utils import guess_extension as _guess
        # map common content types to extensions
        mime_ext = {
            "application/pdf": ".pdf",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
            "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
            "text/csv": ".csv",
            "application/json": ".json",
            "text/xml": ".xml",
            "application/xml": ".xml",
            "text/html": ".html",
            "application/zip": ".zip",
        }.get(file.content_type.split(";")[0].strip(), "")
        ext = mime_ext

    # Save upload first, then submit the job (so the worker finds the file)
    dest = Path(settings.upload_dir) / "placeholder"
    dest.parent.mkdir(parents=True, exist_ok=True)
    async with aiofiles.open(dest, "wb") as out:
        while chunk := await file.read(8192):
            await out.write(chunk)

    job = get_queue().submit(filename=file.filename, content_type=file.content_type)
    # Move saved bytes to job id location, preserving extension for detection
    saved = Path(settings.upload_dir) / "placeholder"
    target = Path(settings.upload_dir) / f"{job.id}{ext}"
    saved.replace(target)

    return job.to_info()


@router.post("/url", response_model=JobInfo)
async def convert_url_job(
    request: ConversionRequest,
    settings: Settings = Depends(get_settings),
) -> JobInfo:
    """Submit a URL for asynchronous conversion."""
    if request.source_type != "url":
        raise HTTPException(status_code=400, detail="source_type must be 'url'")
    job = get_queue().submit(filename=None, content_type="url")

    def _run(j: Any) -> None:
        try:
            result = convert_url(settings, request.source, **request.options)
            out_dir = Path(settings.output_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"{j.id}.md"
            out_path.write_text(result.markdown, encoding="utf-8")
            j.complete(
                markdown=result.markdown,
                source_format=result.source_format,
                converter_used=result.converter_used,
                metadata=result.metadata,
                warnings=result.warnings,
            )
            j.output_path = str(out_path)
        except Exception as exc:
            j.fail(str(exc))

    job._handler = _run  # type: ignore
    return job.to_info()


@router.post("/text", response_model=ConversionResponse)
async def convert_text_now(
    request: ConversionRequest,
    settings: Settings = Depends(get_settings),
) -> ConversionResponse:
    """Synchronously convert a small text payload."""
    if request.source_type != "text":
        raise HTTPException(status_code=400, detail="source_type must be 'text'")
    import time

    start = time.perf_counter()
    result = convert_text(settings, request.source, **request.options)
    duration = (time.perf_counter() - start) * 1000
    return ConversionResponse(
        markdown=result.markdown,
        title=result.title,
        source_format=result.source_format,
        converter_used=result.converter_used,
        metadata=result.metadata,
        warnings=result.warnings,
        duration_ms=round(duration, 1),
    )


@router.get("/jobs", response_model=list[JobInfo])
async def list_jobs(
    limit: int = Query(100, ge=1, le=1000),
) -> list[JobInfo]:
    """List recent conversion jobs."""
    return [j.to_info() for j in get_queue().list_jobs(limit=limit)]


@router.get("/jobs/{job_id}", response_model=JobResult)
async def get_job(job_id: str) -> JobResult:
    """Get the status and result of a job."""
    job = get_queue().get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    markdown = None
    output_url = None
    if job.status == JobStatus.COMPLETED and job.output_path:
        markdown = job.markdown
        output_url = f"/convert/output/{job_id}"

    return JobResult(job=job.to_info(), markdown=markdown, output_url=output_url)


@router.get("/output/{job_id}")
async def get_output(job_id: str) -> FileResponse:
    """Download the Markdown output of a completed job."""
    job = get_queue().get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if not job.output_path or not Path(job.output_path).exists():
        raise HTTPException(status_code=404, detail="Output not available")
    fname = (job.filename or "output") + ".md"
    return FileResponse(
        job.output_path,
        filename=fname,
        media_type="text/markdown",
    )


@router.post("/jobs/{job_id}/cancel", response_model=JobInfo)
async def cancel_job(job_id: str) -> JobInfo:
    """Cancel a queued or processing job."""
    job = get_queue().get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED):
        raise HTTPException(status_code=409, detail="Job already terminal")
    from datetime import datetime, timezone

    job.status = JobStatus.CANCELLED
    job.completed_at = datetime.now(timezone.utc)
    job.updated_at = job.completed_at
    return job.to_info()


@router.get("/converters")
async def list_converters(settings: Settings = Depends(get_settings)) -> Any:
    """List available converters and their supported formats."""
    engine = get_engine(settings)
    return {"converters": engine.list_converters()}

# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Conversion service wrapping the DOCUVEX core engine."""

from __future__ import annotations

import io
import logging
import time
from pathlib import Path
from typing import Any, Optional

from docuvex_core import Docuvex, ConversionResult
from docuvex_core._exceptions import DocuvexError

from ..core.config import Settings
from .queue import Job, get_queue

logger = logging.getLogger("docuvex_api.engine")

_engine: Optional[Docuvex] = None


def get_engine(settings: Settings) -> Docuvex:
    """Return a cached Docuvex engine instance."""
    global _engine
    if _engine is None:
        _engine = Docuvex(
            allow_remote=settings.allow_remote,
            llm_model=settings.llm_model if settings.enable_llm_caption else None,
        )
    return _engine


def convert_text(settings: Settings, text: str, **options: Any) -> ConversionResult:
    """Convert raw text content."""
    engine = get_engine(settings)
    stream = io.BytesIO(text.encode("utf-8"))
    from docuvex_core._stream_info import StreamInfo

    info = StreamInfo(extension=".txt", mimetype="text/plain")
    return engine.convert_stream(stream, stream_info=info, **options)


def convert_url(settings: Settings, url: str, **options: Any) -> ConversionResult:
    """Convert a remote URL."""
    engine = get_engine(settings)
    return engine.convert_url(url, **options)


def convert_file(
    settings: Settings,
    file_path: Path,
    **options: Any,
) -> ConversionResult:
    """Convert a local file by path."""
    engine = get_engine(settings)
    return engine.convert_local(str(file_path), **options)


def handle_job(job: Job) -> None:
    """Job handler: process an uploaded file and store the result."""
    settings = job.settings
    start = time.perf_counter()

    # Locate the uploaded file (may have an extension appended)
    upload_dir = Path(settings.upload_dir)
    upload_path = upload_dir / job.id
    if not upload_path.exists():
        # Try with common extensions
        for ext in [".pdf", ".docx", ".pptx", ".xlsx", ".csv", ".json", ".xml", ".html", ".txt", ".zip", ".jpg", ".jpeg", ".png"]:
            candidate = upload_dir / f"{job.id}{ext}"
            if candidate.exists():
                upload_path = candidate
                break
    if not upload_path.exists():
        job.fail(f"Uploaded file not found: {upload_path}")
        return

    try:
        result = convert_file(settings, upload_path)
    except DocuvexError as exc:
        job.fail(f"Conversion failed: {exc}")
        return
    except Exception as exc:
        logger.exception("Unexpected error converting job %s", job.id)
        job.fail(f"Unexpected error: {exc}")
        return

    # Persist output
    out_dir = Path(settings.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{job.id}.md"
    out_path.write_text(result.markdown, encoding="utf-8")

    duration = (time.perf_counter() - start) * 1000
    job.complete(
        markdown=result.markdown,
        source_format=result.source_format,
        converter_used=result.converter_used,
        metadata={**result.metadata, "duration_ms": round(duration, 1)},
        warnings=result.warnings,
    )
    job.output_path = str(out_path)
    logger.info(
        "Job %s completed in %.1fms via %s",
        job.id,
        duration,
        result.converter_used,
    )

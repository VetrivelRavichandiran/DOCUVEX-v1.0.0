# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""In-memory job queue with worker pool."""

from __future__ import annotations

import asyncio
import logging
import os
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from typing import Any, Callable, Dict, Optional

from ..core.config import Settings
from ..schemas import JobInfo, JobStatus

logger = logging.getLogger("docuvex_api.queue")


class Job:
    """Internal job representation."""

    def __init__(
        self,
        id: str,
        filename: Optional[str],
        content_type: Optional[str],
        settings: Settings,
    ) -> None:
        self.id = id
        self.filename = filename
        self.content_type = content_type
        self.settings = settings
        self.status = JobStatus.QUEUED
        self.created_at = datetime.now(timezone.utc)
        self.updated_at = self.created_at
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self.source_format: Optional[str] = None
        self.converter_used: Optional[str] = None
        self.metadata: Dict[str, Any] = {}
        self.warnings: list[str] = []
        self.error: Optional[str] = None
        self.output_path: Optional[str] = None
        self.markdown: Optional[str] = None

    def to_info(self) -> JobInfo:
        return JobInfo(
            id=self.id,
            status=self.status,
            filename=self.filename,
            created_at=self.created_at,
            updated_at=self.updated_at,
            started_at=self.started_at,
            completed_at=self.completed_at,
            source_format=self.source_format,
            converter_used=self.converter_used,
            metadata=self.metadata,
            warnings=self.warnings,
            error=self.error,
            output_path=self.output_path,
        )

    def fail(self, error: str) -> None:
        self.status = JobStatus.FAILED
        self.error = error
        self.updated_at = datetime.now(timezone.utc)
        self.completed_at = self.updated_at

    def complete(
        self,
        markdown: str,
        source_format: str | None = None,
        converter_used: str | None = None,
        metadata: dict | None = None,
        warnings: list[str] | None = None,
    ) -> None:
        self.status = JobStatus.COMPLETED
        self.markdown = markdown
        self.source_format = source_format
        self.converter_used = converter_used
        if metadata:
            self.metadata = metadata
        if warnings:
            self.warnings = warnings
        self.updated_at = datetime.now(timezone.utc)
        self.completed_at = self.updated_at


class JobQueue:
    """Thread-safe job queue with a bounded worker pool."""

    def __init__(self, settings: Settings, handler: Callable[[Job], None]) -> None:
        self._settings = settings
        self._handler = handler
        self._jobs: Dict[str, Job] = {}
        self._queue: "Queue[str]" = Queue()
        self._lock = asyncio.Lock()
        self._workers: list[Thread] = []
        self._running = False
        self._start_time = time.time()

    def start(self, max_workers: int | None = None) -> None:
        """Start worker threads."""
        if self._running:
            return
        self._running = True
        n = max_workers or self._settings.max_concurrent_jobs
        for i in range(n):
            t = Thread(target=self._worker_loop, name=f"DOCUVEX-worker-{i}", daemon=True)
            t.start()
            self._workers.append(t)
        logger.info("Job queue started with %d workers", n)

    def stop(self) -> None:
        self._running = False
        for _ in self._workers:
            self._queue.put_nowait("__shutdown__")
        for t in self._workers:
            t.join(timeout=5)
        self._workers.clear()
        logger.info("Job queue stopped")

    def submit(self, filename: str | None, content_type: str | None = None) -> Job:
        """Enqueue a new job and return it."""
        job = Job(
            id=str(uuid.uuid4()),
            filename=filename,
            content_type=content_type,
            settings=self._settings,
        )
        self._jobs[job.id] = job
        self._queue.put_nowait(job.id)
        job.updated_at = datetime.now(timezone.utc)
        logger.info("Job %s queued: %s", job.id, filename)
        return job

    def get(self, job_id: str) -> Job | None:
        return self._jobs.get(job_id)

    def list_jobs(self, limit: int = 100) -> list[Job]:
        return list(self._jobs.values())[-limit:]

    def stats(self) -> Dict[str, int]:
        counts = {s.value: 0 for s in JobStatus}
        for job in self._jobs.values():
            counts[job.status.value] += 1
        counts["total"] = len(self._jobs)
        return counts

    def uptime(self) -> float:
        return time.time() - self._start_time

    def _worker_loop(self) -> None:
        while self._running:
            try:
                job_id = self._queue.get(timeout=1.0)
            except Empty:
                continue
            if job_id == "__shutdown__":
                break
            job = self._jobs.get(job_id)
            if not job:
                continue
            self._process(job)

    def _process(self, job: Job) -> None:
        job.status = JobStatus.PROCESSING
        job.started_at = datetime.now(timezone.utc)
        job.updated_at = job.started_at
        try:
            # Support per-job custom handlers (e.g. URL conversions)
            handler = getattr(job, "_handler", None) or self._handler
            handler(job)
        except Exception as exc:
            logger.exception("Job %s failed", job.id)
            job.fail(str(exc))


# Singleton instance created by the app
_queue: Optional[JobQueue] = None


def get_queue() -> JobQueue:
    assert _queue is not None, "Job queue not initialised"
    return _queue


def init_queue(settings: Settings, handler: Callable[[Job], None]) -> JobQueue:
    global _queue
    _queue = JobQueue(settings, handler)
    return _queue

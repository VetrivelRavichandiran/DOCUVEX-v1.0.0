# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""YouTube transcript converter."""

from __future__ import annotations

import re
from typing import Any, BinaryIO

from .._base import ConversionResult, DocumentConverter
from .._exceptions import ConversionAttemptFailed, MissingDependencyError
from .._stream_info import StreamInfo


class YouTubeConverter(DocumentConverter):
    """Fetches YouTube video transcripts and converts them to Markdown."""

    @property
    def name(self) -> str:
        return "YouTubeConverter"

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
    ) -> bool:
        url = stream_info.url or ""
        return bool(re.search(r"(youtube\.com|youtu\.be)", url))

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **options: Any,
    ) -> ConversionResult:
        try:
            from youtube_transcript_api import YouTubeTranscriptApi
        except ImportError as exc:
            from .._exceptions import MissingDependencyError
            raise MissingDependencyError("youtube", "youtube-transcript-api") from exc

        url = stream_info.url or ""
        video_id = self._extract_id(url)
        if not video_id:
            from .._exceptions import ConversionAttemptFailed
            raise ConversionAttemptFailed(self.name, "Could not extract YouTube video ID")

        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            transcript = transcript_list.find_transcript(
                languages=["en", "en-US", "en-GB"]
            )
        except Exception:
            try:
                transcript = transcript_list.find_transcript(["en"])
            except Exception as exc:
                from .._exceptions import ConversionAttemptFailed
                raise ConversionAttemptFailed(
                    self.name, f"Transcript unavailable: {exc}"
                ) from exc

        entries = transcript.fetch()
        lines: list[str] = []
        for entry in entries:
            start = entry.get("start", 0)
            text = entry.get("text", "").strip()
            if text:
                lines.append(f"[{self._fmt_time(start)}] {text}")

        metadata = {
            "video_id": video_id,
            "url": url,
            "duration_seconds": sum(e.get("duration", 0) for e in entries),
            "segments": len(entries),
        }

        return ConversionResult(
            markdown="\n".join(lines) + "\n",
            title=stream_info.filename or f"YouTube: {video_id}",
            source_format="youtube",
            converter_used=self.name,
            metadata=metadata,
        )

    @staticmethod
    def _extract_id(url: str) -> str | None:
        patterns = [
            r"(?:v=|/v/|/embed/|/shorts/)([a-zA-Z0-9_-]{11})",
            r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        ]
        for pat in patterns:
            m = re.search(pat, url)
            if m:
                return m.group(1)
        return None

    @staticmethod
    def _fmt_time(seconds: float) -> str:
        m, s = divmod(int(seconds), 60)
        h, m = divmod(m, 60)
        if h:
            return f"{h:02d}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

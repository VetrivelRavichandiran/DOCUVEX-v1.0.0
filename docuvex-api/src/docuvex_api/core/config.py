# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Application configuration with environment overrides."""

from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the DOCUVEX API."""

    model_config = SettingsConfigDict(
        env_prefix="DOCUVEX_",
        env_file=".env",
        case_sensitive=False,
    )

    app_name: str = "DOCUVEX"
    app_version: str = "1.0.0"
    debug: bool = False

    host: str = "0.0.0.0"
    port: int = 8000

    # Storage
    upload_dir: str = "/opt/sandbox/workspace/DOCUVEX/uploads"
    output_dir: str = "/opt/sandbox/workspace/DOCUVEX/outputs"
    max_upload_mb: int = 50

    # Conversion
    allow_remote: bool = True
    enable_llm_caption: bool = False
    llm_model: Optional[str] = None

    # Job queue
    job_timeout_seconds: int = 300
    max_concurrent_jobs: int = 4

    # CORS
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])


@lru_cache
def get_settings() -> Settings:
    """Return a cached settings instance."""
    return Settings()

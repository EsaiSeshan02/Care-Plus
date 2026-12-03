"""Small environment-backed settings for the FastAPI application."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class BackendSettings:
    app_name: str
    app_version: str
    api_prefix: str
    environment: str
    api_key: str | None


def get_settings() -> BackendSettings:
    """Return non-secret settings, read at application creation time."""

    api_key = os.getenv("CARE_PLUS_API_KEY", "").strip()
    return BackendSettings(
        app_name=os.getenv("CARE_PLUS_API_NAME", "Care-Plus API"),
        app_version=os.getenv("CARE_PLUS_API_VERSION", "1.0.0"),
        api_prefix=os.getenv("CARE_PLUS_API_PREFIX", "/api/v1").rstrip("/"),
        environment=os.getenv("CARE_PLUS_ENV", "development").strip().lower(),
        api_key=api_key or None,
    )

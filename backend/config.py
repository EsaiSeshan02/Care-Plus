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
    auth_secret: str | None
    conversation_retention_days: int
    cors_origins: tuple[str, ...]


def get_settings() -> BackendSettings:
    """Return non-secret settings, read at application creation time."""

    api_key = os.getenv("CARE_PLUS_API_KEY", "").strip()
    auth_secret = os.getenv("CARE_PLUS_AUTH_SECRET", "").strip()
    environment = os.getenv("CARE_PLUS_ENV", "development").strip().lower()
    raw_retention = os.getenv("CARE_PLUS_CONVERSATION_RETENTION_DAYS", "30").strip()
    try:
        retention_days = max(1, int(raw_retention))
    except ValueError:
        retention_days = 30

    configured_origins = os.getenv("CARE_PLUS_CORS_ORIGINS", "")
    cors_origins = tuple(
        origin.strip().rstrip("/")
        for origin in configured_origins.split(",")
        if origin.strip()
    )
    if "*" in cors_origins:
        raise ValueError("Wildcard CORS origins are not allowed")
    if not cors_origins and environment == "development":
        cors_origins = ("http://localhost:5173", "http://127.0.0.1:5173")

    return BackendSettings(
        app_name=os.getenv("CARE_PLUS_API_NAME", "Care-Plus API"),
        app_version=os.getenv("CARE_PLUS_API_VERSION", "1.0.0"),
        api_prefix=os.getenv("CARE_PLUS_API_PREFIX", "/api/v1").rstrip("/"),
        environment=environment,
        api_key=api_key or None,
        auth_secret=auth_secret or None,
        conversation_retention_days=retention_days,
        cors_origins=cors_origins,
    )

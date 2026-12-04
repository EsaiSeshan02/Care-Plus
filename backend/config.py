"""Small environment-backed settings for the FastAPI application."""

from __future__ import annotations

import os
from dataclasses import dataclass
<<<<<<< HEAD
=======
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional fallback
    load_dotenv = None

_ROOT_DIR = Path(__file__).resolve().parent.parent
if load_dotenv is not None:
    load_dotenv(_ROOT_DIR / ".env", override=False)
    load_dotenv(_ROOT_DIR / "backend" / ".env", override=False)
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd


@dataclass(frozen=True)
class BackendSettings:
    app_name: str
    app_version: str
    api_prefix: str
    environment: str
    api_key: str | None
<<<<<<< HEAD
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
=======
    livekit_url: str | None
    livekit_api_key: str | None
    livekit_api_secret: str | None
    livekit_token_ttl_seconds: int
    cors_origins: tuple[str, ...]


def _parse_int_env(name: str, default: int, *, minimum: int, maximum: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        return default
    return max(minimum, min(maximum, value))


def get_settings() -> BackendSettings:
    """Return settings read from environment variables at application/request time."""

    api_key = os.getenv("CARE_PLUS_API_KEY", "").strip()
    livekit_url = os.getenv("LIVEKIT_URL", "").strip()
    livekit_api_key = os.getenv("LIVEKIT_API_KEY", "").strip()
    livekit_api_secret = os.getenv("LIVEKIT_API_SECRET", "").strip()
    raw_origins = os.getenv(
        "CARE_PLUS_CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    cors_origins = tuple(origin.strip() for origin in raw_origins.split(",") if origin.strip())
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

    return BackendSettings(
        app_name=os.getenv("CARE_PLUS_API_NAME", "Care-Plus API"),
        app_version=os.getenv("CARE_PLUS_API_VERSION", "1.0.0"),
        api_prefix=os.getenv("CARE_PLUS_API_PREFIX", "/api/v1").rstrip("/"),
<<<<<<< HEAD
        environment=environment,
        api_key=api_key or None,
        auth_secret=auth_secret or None,
        conversation_retention_days=retention_days,
=======
        environment=os.getenv("CARE_PLUS_ENV", "development").strip().lower(),
        api_key=api_key or None,
        livekit_url=livekit_url or None,
        livekit_api_key=livekit_api_key or None,
        livekit_api_secret=livekit_api_secret or None,
        livekit_token_ttl_seconds=_parse_int_env(
            "LIVEKIT_TOKEN_TTL_SECONDS", 900, minimum=60, maximum=3600
        ),
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        cors_origins=cors_origins,
    )

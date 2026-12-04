"""Environment configuration for the VoxMate AI LiveKit Agent worker."""

from __future__ import annotations

import os
from dataclasses import dataclass


class ConfigurationError(ValueError):
    """Raised when required LiveKit or provider environment variables are missing."""


@dataclass(frozen=True)
class LiveKitAgentConfig:
    livekit_url: str
    livekit_api_key: str
    livekit_api_secret: str
    deepgram_api_key: str
    llm_api_key: str
    llm_model: str
    cartesia_api_key: str
    database_url: str
    care_plus_api_key: str | None = None
    default_service_id: str | None = None
    default_timezone_offset: str = "+00:00"

    @classmethod
    def from_env(cls, *, require_providers: bool = True) -> "LiveKitAgentConfig":
        """Load and validate configuration from environment variables."""
        livekit_url = os.getenv("LIVEKIT_URL", "").strip()
        livekit_api_key = os.getenv("LIVEKIT_API_KEY", "").strip()
        livekit_api_secret = os.getenv("LIVEKIT_API_SECRET", "").strip()
        deepgram_api_key = os.getenv("DEEPGRAM_API_KEY", "").strip()
        llm_api_key = os.getenv("LLM_API_KEY", "").strip()
        llm_model = os.getenv("LLM_MODEL", "gemini-2.5-flash").strip()
        cartesia_api_key = os.getenv("CARTESIA_API_KEY", "").strip()
        database_url = os.getenv("DATABASE_URL", "sqlite:///./care_plus.db").strip()
        care_plus_api_key = os.getenv("CARE_PLUS_API_KEY", "").strip() or None
        default_service_id = os.getenv("CARE_PLUS_DEFAULT_SERVICE_ID", "").strip() or None
        default_timezone_offset = os.getenv("CARE_PLUS_TIMEZONE_OFFSET", "+00:00").strip() or "+00:00"

        missing: list[str] = []
        if not livekit_url:
            missing.append("LIVEKIT_URL")
        if not livekit_api_key:
            missing.append("LIVEKIT_API_KEY")
        if not livekit_api_secret:
            missing.append("LIVEKIT_API_SECRET")

        if require_providers:
            if not deepgram_api_key:
                missing.append("DEEPGRAM_API_KEY")
            if not llm_api_key:
                missing.append("LLM_API_KEY")
            if not cartesia_api_key:
                missing.append("CARTESIA_API_KEY")

        if missing:
            raise ConfigurationError(
                "Missing required environment variable(s): " + ", ".join(missing)
            )

        return cls(
            livekit_url=livekit_url,
            livekit_api_key=livekit_api_key,
            livekit_api_secret=livekit_api_secret,
            deepgram_api_key=deepgram_api_key,
            llm_api_key=llm_api_key,
            llm_model=llm_model,
            cartesia_api_key=cartesia_api_key,
            database_url=database_url,
            care_plus_api_key=care_plus_api_key,
            default_service_id=default_service_id,
            default_timezone_offset=default_timezone_offset,
        )

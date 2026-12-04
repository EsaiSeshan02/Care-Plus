"""Server-side LiveKit room token generation service."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

from livekit import api as livekit_api

from ..config import BackendSettings, get_settings
from ..errors import BackendError
from ..schemas import LiveKitTokenRead, LiveKitTokenRequest


def generate_livekit_token(
    payload: LiveKitTokenRequest,
    *,
    settings: BackendSettings | None = None,
) -> LiveKitTokenRead:
    """Create a short-lived, least-privilege LiveKit JWT for a browser caller."""
    cfg = settings or get_settings()

    if not cfg.livekit_url or not cfg.livekit_api_key or not cfg.livekit_api_secret:
        raise BackendError(
            503,
            "LIVEKIT_NOT_CONFIGURED",
            "LiveKit voice service is not configured",
        )

    if not cfg.livekit_url.startswith(("wss://", "ws://")):
        raise BackendError(
            503,
            "INVALID_LIVEKIT_URL",
            "LiveKit server URL configuration is invalid",
        )

    room_name = payload.room_name or f"careplus-{uuid.uuid4().hex[:12]}"
    participant_identity = payload.participant_identity or f"patient-{uuid.uuid4().hex[:12]}"
    ttl = timedelta(seconds=cfg.livekit_token_ttl_seconds)
    expires_at = datetime.now(timezone.utc) + ttl

    grants = livekit_api.VideoGrants(
        room_join=True,
        room=room_name,
        can_publish=True,
        can_subscribe=True,
        can_publish_data=True,
        can_publish_sources=["microphone"],
        room_create=False,
        room_admin=False,
        room_list=False,
        room_record=False,
    )

    token_builder = (
        livekit_api.AccessToken(cfg.livekit_api_key, cfg.livekit_api_secret)
        .with_identity(participant_identity)
        .with_ttl(ttl)
        .with_grants(grants)
    )
    if payload.participant_name:
        token_builder = token_builder.with_name(payload.participant_name)

    jwt_token = token_builder.to_jwt()

    return LiveKitTokenRead(
        server_url=cfg.livekit_url,
        participant_token=jwt_token,
        room_name=room_name,
        participant_identity=participant_identity,
        expires_at=expires_at,
    )

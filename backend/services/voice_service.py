"""LiveKit & STT/TTS configuration inspection and HS256 access-token generator."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from dataclasses import dataclass
from typing import Any

from ..errors import BackendError

_PLACEHOLDER_MARKERS = (
    "replace_with",
    "your-livekit-host",
    "example",
    "changeme",
    "placeholder",
    "<",
    ">",
)


def _is_real_secret(value: str | None) -> bool:
    if not value:
        return False
    cleaned = value.strip()
    if len(cleaned) < 6:
        return False
    lowered = cleaned.lower()
    return not any(marker in lowered for marker in _PLACEHOLDER_MARKERS)


def _is_real_livekit_url(value: str | None) -> bool:
    if not value:
        return False
    cleaned = value.strip()
    lowered = cleaned.lower()
    if any(marker in lowered for marker in _PLACEHOLDER_MARKERS):
        return False
    return lowered.startswith(("wss://", "ws://", "https://", "http://"))


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


@dataclass(frozen=True)
class VoiceConfigStatus:
    livekit_configured: bool
    stt_configured: bool
    tts_configured: bool
    llm_configured: bool
    livekit_url: str | None
    mode: str
    message: str


def get_voice_status() -> VoiceConfigStatus:
    """Inspect environment variables truthfully without exposing any secret values."""

    lk_url = os.getenv("LIVEKIT_URL", "").strip()
    lk_key = os.getenv("LIVEKIT_API_KEY", "").strip()
    lk_secret = os.getenv("LIVEKIT_API_SECRET", "").strip()

    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    llm_key = os.getenv("CARE_PLUS_LLM_API_KEY", "").strip() or openai_key
    stt_key = os.getenv("CARE_PLUS_STT_API_KEY", "").strip() or openai_key
    tts_key = os.getenv("CARE_PLUS_TTS_API_KEY", "").strip() or openai_key

    livekit_ok = _is_real_livekit_url(lk_url) and _is_real_secret(lk_key) and _is_real_secret(lk_secret)
    stt_ok = _is_real_secret(stt_key)
    tts_ok = _is_real_secret(tts_key)
    llm_ok = _is_real_secret(llm_key)

    if livekit_ok and stt_ok and tts_ok:
        mode = "livekit"
        message = "LiveKit real-time voice transport and STT/TTS providers are configured."
    elif livekit_ok:
        mode = "livekit_partial"
        message = (
            "LiveKit server credentials are present, but external STT/TTS keys are not yet configured. "
            "Browser voice and text receptionist remain available."
        )
    else:
        mode = "browser_fallback"
        message = (
            "LiveKit real-time voice transport and external STT/TTS keys are not configured. "
            "You can use Browser Voice (if supported by your browser) or the unified Text Receptionist."
        )

    return VoiceConfigStatus(
        livekit_configured=livekit_ok,
        stt_configured=stt_ok,
        tts_configured=tts_ok,
        llm_configured=llm_ok,
        livekit_url=lk_url if livekit_ok else None,
        mode=mode,
        message=message,
    )


def create_livekit_access_token(
    *,
    room_name: str,
    participant_identity: str,
    participant_name: str | None = None,
    ttl_seconds: int = 3600,
) -> dict[str, Any]:
    """Generate a standard HS256 LiveKit JWT when real server credentials are configured."""

    status = get_voice_status()
    if not status.livekit_configured or not status.livekit_url:
        raise BackendError(
            503,
            "LIVEKIT_NOT_CONFIGURED",
            "LiveKit server credentials are not configured in this environment.",
        )

    api_key = os.environ["LIVEKIT_API_KEY"].strip()
    api_secret = os.environ["LIVEKIT_API_SECRET"].strip()
    now = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "iss": api_key,
        "sub": participant_identity,
        "nbf": now,
        "exp": now + max(60, min(ttl_seconds, 86400)),
        "name": participant_name or participant_identity,
        "video": {
            "roomJoin": True,
            "room": room_name,
            "canPublish": True,
            "canSubscribe": True,
            "canPublishData": True,
        },
    }
    encoded_header = _b64url(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    encoded_payload = _b64url(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    signature = _b64url(hmac.new(api_secret.encode("utf-8"), signing_input, hashlib.sha256).digest())
    return {
        "token": f"{encoded_header}.{encoded_payload}.{signature}",
        "url": status.livekit_url,
        "room_name": room_name,
        "identity": participant_identity,
        "expires_at": now + max(60, min(ttl_seconds, 86400)),
    }

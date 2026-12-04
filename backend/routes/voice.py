"""Voice configuration status and LiveKit token routes."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from ..schemas import Envelope
from ..services.voice_service import create_livekit_access_token, get_voice_status

router = APIRouter(tags=["voice"])


class VoiceTokenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    session_id: str | None = Field(default=None, min_length=1, max_length=128)
    participant_name: str | None = Field(default=None, min_length=1, max_length=120)


@router.get("/voice/status", response_model=Envelope[dict[str, Any]])
def voice_status() -> dict[str, Any]:
    status = get_voice_status()
    return {
        "success": True,
        "message": status.message,
        "data": {
            "livekit_configured": status.livekit_configured,
            "stt_configured": status.stt_configured,
            "tts_configured": status.tts_configured,
            "llm_configured": status.llm_configured,
            "livekit_url": status.livekit_url,
            "mode": status.mode,
        },
    }


@router.post("/voice/token", response_model=Envelope[dict[str, Any]])
def voice_token(payload: VoiceTokenRequest) -> dict[str, Any]:
    session_id = payload.session_id or str(uuid.uuid4())
    room_name = f"care-plus-{session_id[:48]}"
    identity = f"patient-{session_id[:36]}"
    token_data = create_livekit_access_token(
        room_name=room_name,
        participant_identity=identity,
        participant_name=payload.participant_name or "Care Plus Patient",
    )
    return {
        "success": True,
        "message": "LiveKit voice token generated",
        "data": token_data,
    }

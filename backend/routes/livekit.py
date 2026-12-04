"""LiveKit session token endpoint."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from ..schemas import Envelope, LiveKitTokenRead, LiveKitTokenRequest
from ..services.livekit_service import generate_livekit_token

router = APIRouter(prefix="/livekit", tags=["livekit"])


@router.post("/token", response_model=Envelope[LiveKitTokenRead])
def create_livekit_token(payload: LiveKitTokenRequest | None = None) -> dict[str, Any]:
    request_payload = payload or LiveKitTokenRequest()
    token_data = generate_livekit_token(request_payload)
    return {
        "success": True,
        "message": "LiveKit session token generated",
        "data": token_data,
        "error_code": None,
    }

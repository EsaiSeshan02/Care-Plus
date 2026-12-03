"""HTTP integration with the existing conversational AI agent."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from ai_agent.models import ConversationRequest

from ..dependencies import get_agent_service
from ..schemas import AgentTurnRead, AgentTurnRequest, Envelope
from ..services.agent_service import AgentService

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/turn", response_model=Envelope[AgentTurnRead])
def process_turn(
    payload: AgentTurnRequest,
    service: AgentService = Depends(get_agent_service),
) -> dict[str, Any]:
    result = service.process_turn(
        ConversationRequest(
            session_id=payload.session_id,
            message=payload.message,
            user_id=payload.user_id,
            metadata=payload.metadata,
        )
    )
    data = AgentTurnRead(
        success=result.success,
        intent=result.intent.value,
        message=result.message,
        data=dict(result.data),
        needs_confirmation=result.needs_confirmation,
        missing_slots=list(result.missing_slots),
        error_code=result.error_code,
    )
    return {
        "success": result.success,
        "message": result.message,
        "data": data,
        "error_code": result.error_code,
    }

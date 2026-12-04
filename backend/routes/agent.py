"""HTTP integration with the existing conversational AI agent."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from ai_agent.models import ConversationRequest
<<<<<<< HEAD
from database.models import User

from ..dependencies import get_agent_service, get_optional_current_user
from ..errors import BackendError
=======

from ..dependencies import get_agent_service
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
from ..schemas import AgentTurnRead, AgentTurnRequest, Envelope
from ..services.agent_service import AgentService

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/turn", response_model=Envelope[AgentTurnRead])
def process_turn(
    payload: AgentTurnRequest,
<<<<<<< HEAD
    current_user: User | None = Depends(get_optional_current_user),
    service: AgentService = Depends(get_agent_service),
) -> dict[str, Any]:
    effective_user_id = payload.user_id
    if current_user is not None and current_user.role == "patient":
        if payload.user_id and payload.user_id != current_user.id:
            raise BackendError(403, "FORBIDDEN", "Cannot execute agent actions for another patient")
        meta_user = payload.metadata.get("user_id")
        if meta_user and str(meta_user) != current_user.id:
            raise BackendError(403, "FORBIDDEN", "Cannot execute agent actions for another patient")
        effective_user_id = current_user.id

=======
    service: AgentService = Depends(get_agent_service),
) -> dict[str, Any]:
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    result = service.process_turn(
        ConversationRequest(
            session_id=payload.session_id,
            message=payload.message,
<<<<<<< HEAD
            user_id=effective_user_id,
=======
            user_id=payload.user_id,
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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

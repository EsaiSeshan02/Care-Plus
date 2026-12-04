from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping, Optional


class Intent(str, Enum):
    """Supported Care-Plus conversation intents."""

    BOOK_APPOINTMENT = "BOOK_APPOINTMENT"
    CHECK_AVAILABILITY = "CHECK_AVAILABILITY"
    RESCHEDULE_APPOINTMENT = "RESCHEDULE_APPOINTMENT"
    CANCEL_APPOINTMENT = "CANCEL_APPOINTMENT"
<<<<<<< HEAD
    DOCTOR_ENQUIRY = "DOCTOR_ENQUIRY"
    GENERAL_ENQUIRY = "GENERAL_ENQUIRY"
    EMERGENCY_ALERT = "EMERGENCY_ALERT"
=======
    GENERAL_ENQUIRY = "GENERAL_ENQUIRY"
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    HUMAN_HANDOFF = "HUMAN_HANDOFF"


@dataclass
class ConversationRequest:
    """Input provided to the agent for one conversation turn."""

    session_id: str
    message: str
    user_id: Optional[str] = None
    metadata: Mapping[str, Any] = field(default_factory=dict)


@dataclass
class ToolRequest:
    """A typed tool invocation prepared by the agent."""

    tool: str
    parameters: dict[str, Any] = field(default_factory=dict)
    idempotency_key: Optional[str] = None


@dataclass
class ToolResult:
    """Normalized result returned by a backend tool."""

    success: bool
    message: str
    data: Mapping[str, Any] = field(default_factory=dict)
    error_code: Optional[str] = None

    @classmethod
    def from_response(cls, response: Mapping[str, Any]) -> "ToolResult":
        """Normalize a backend success/failure JSON envelope."""

        success = bool(response.get("success", False))
        message = str(response.get("message") or "The request could not be completed")
        data = response.get("data")
        if not isinstance(data, Mapping):
            data = {}
        error_code = response.get("error_code")
        return cls(
            success=success,
            message=message,
            data=dict(data),
            error_code=str(error_code) if error_code is not None else None,
        )


@dataclass
class AgentResponse:
    """Predictable response returned to a voice or chat integration."""

    success: bool
    intent: Intent
    message: str
    data: Mapping[str, Any] = field(default_factory=dict)
    needs_confirmation: bool = False
    missing_slots: tuple[str, ...] = ()
    error_code: Optional[str] = None

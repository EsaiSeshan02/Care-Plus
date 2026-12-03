"""Care-Plus AI agent package.

The package coordinates conversation state, intent recognition, and backend
tool calls. It intentionally does not implement database or HTTP API logic.
"""

from .agent import CarePlusAgent
from .models import (
    AgentResponse,
    ConversationRequest,
    Intent,
    ToolRequest,
    ToolResult,
)

__all__ = [
    "AgentResponse",
    "CarePlusAgent",
    "ConversationRequest",
    "Intent",
    "ToolRequest",
    "ToolResult",
]

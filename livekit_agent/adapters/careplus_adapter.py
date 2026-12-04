"""Async adapter bridging LiveKit voice turns to the existing AgentService."""

from __future__ import annotations

import asyncio
from typing import Any, Mapping

from ai_agent.models import AgentResponse, ConversationRequest
from backend.services.agent_service import AgentService


class CarePlusVoiceAdapter:
    """Delegates voice turns to the existing CarePlus AgentService.

    Uses ``asyncio.to_thread`` so synchronous SQLAlchemy database operations
    never block the LiveKit asyncio event loop.
    """

    def __init__(
        self,
        agent_service: AgentService | None = None,
        *,
        default_metadata: Mapping[str, Any] | None = None,
    ) -> None:
        self.agent_service = agent_service or AgentService()
        self.default_metadata = dict(default_metadata or {})

    async def handle_user_utterance(
        self,
        *,
        session_id: str,
        utterance: str,
        user_id: str | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> AgentResponse:
        """Process a recognized user utterance through CarePlusAgent and DB tools."""
        merged_metadata = dict(self.default_metadata)
        if metadata:
            merged_metadata.update(metadata)

        request = ConversationRequest(
            session_id=session_id,
            message=utterance,
            user_id=user_id,
            metadata=merged_metadata,
        )
        return await asyncio.to_thread(self.agent_service.process_turn, request)

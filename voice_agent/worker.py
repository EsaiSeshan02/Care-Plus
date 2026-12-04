"""Cascaded LiveKit Voice Receptionist Worker for Care Plus.

Pipeline:
  LiveKit Audio Track -> OpenAI STT (gpt-4o-mini-transcribe)
  -> CarePlusAgent (DB-backed doctor directory, clinic KB, slot checks & booking)
  -> OpenAI TTS (gpt-4o-mini-tts) -> LiveKit Audio Track

Requires external packages (`livekit-agents`, `livekit-plugins-openai`, `livekit-plugins-silero`)
and valid server credentials (`LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`, `OPENAI_API_KEY`).
"""

from __future__ import annotations

import logging
import os

from ai_agent.models import ConversationRequest
from backend.services.agent_service import AgentService, DatabaseToolClient

logger = logging.getLogger(__name__)


def build_agent_turn_handler() -> AgentService:
    """Return the shared database-backed Care Plus agent used by both voice and text."""
    return AgentService(tool_client=DatabaseToolClient())


def run_worker() -> None:
    """Start the LiveKit Agents worker when optional dependencies and credentials exist."""
    try:
        from livekit.agents import Agent, AgentSession, JobContext, WorkerOptions, cli
        from livekit.plugins import openai as lk_openai
        from livekit.plugins import silero
    except ImportError as exc:
        raise RuntimeError(
            "LiveKit worker dependencies are not installed. Install `livekit-agents`, "
            "`livekit-plugins-openai`, and `livekit-plugins-silero`, and configure LIVEKIT_* and OPENAI_API_KEY."
        ) from exc

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is required for OpenAI STT/TTS voice pipeline.")

    agent_service = build_agent_turn_handler()

    class CarePlusVoiceReceptionist(Agent):
        def __init__(self, session_id: str) -> None:
            super().__init__(
                instructions=(
                    "You are the Care Plus hospital receptionist. Keep replies warm, clear, and concise. "
                    "Never invent appointment availability or clinic facts."
                )
            )
            self.care_plus_session_id = session_id

        async def on_user_turn_completed(self, turn_ctx, new_message) -> None:
            text = getattr(new_message, "text_content", "") or str(new_message)
            result = agent_service.process_turn(
                ConversationRequest(session_id=self.care_plus_session_id, message=text)
            )
            await self.session.say(result.message, allow_interruptions=True)

    async def entrypoint(ctx: JobContext) -> None:
        await ctx.connect()
        session = AgentSession(
            vad=silero.VAD.load(),
            stt=lk_openai.STT(model=os.getenv("CARE_PLUS_STT_MODEL", "gpt-4o-mini-transcribe")),
            tts=lk_openai.TTS(model=os.getenv("CARE_PLUS_TTS_MODEL", "gpt-4o-mini-tts"), voice="nova"),
        )
        await session.start(
            room=ctx.room,
            agent=CarePlusVoiceReceptionist(session_id=ctx.room.name or "livekit-session"),
        )

    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))


if __name__ == "__main__":
    run_worker()

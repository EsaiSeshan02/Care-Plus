"""LiveKit AgentSession and CarePlus voice agent pipeline."""

from __future__ import annotations

import logging
from typing import Any

from livekit.agents import Agent, AgentSession, llm, room_io
from livekit.plugins import cartesia, deepgram, silero

from .adapters.careplus_adapter import CarePlusVoiceAdapter
from .config import LiveKitAgentConfig

logger = logging.getLogger(__name__)

DEFAULT_GREETING = (
    "Hello, thank you for calling CarePlus Clinic. "
    "I am VoxMate, your virtual receptionist. How can I help you today?"
)

RECEPTIONIST_INSTRUCTIONS = (
    "You are VoxMate AI, the virtual voice receptionist for CarePlus Clinic. "
    "Be calm, concise, and helpful. Handle appointment booking, availability, "
    "rescheduling, cancellation, clinic information, and human handoff."
)


class CarePlusVoiceAgent(Agent):
    """LiveKit Agent that delegates every user turn to CarePlusAgent."""

    def __init__(
        self,
        *,
        session_id: str,
        adapter: CarePlusVoiceAdapter,
        user_id: str | None = None,
        greeting: str = DEFAULT_GREETING,
    ) -> None:
        super().__init__(instructions=RECEPTIONIST_INSTRUCTIONS)
        self.session_id = session_id
        self.adapter = adapter
        self.user_id = user_id
        self.greeting = greeting

    async def on_enter(self) -> None:
        """Greet the patient when they join the LiveKit voice session."""
        if self.greeting:
            self.session.say(self.greeting, allow_interruptions=True)

    async def on_user_turn_completed(
        self,
        turn_ctx: llm.ChatContext,
        new_message: llm.ChatMessage,
    ) -> None:
        """Route transcribed patient speech to CarePlusAgent and speak the reply.

        Raises ``llm.StopResponse`` so LiveKit does not invoke a second LLM
        outside ``CarePlusAgent``.
        """
        user_text = (new_message.text_content or "").strip()
        if not user_text:
            raise llm.StopResponse()

        try:
            response = await self.adapter.handle_user_utterance(
                session_id=self.session_id,
                utterance=user_text,
                user_id=self.user_id,
            )
            reply_text = response.message or (
                "I'm sorry, I didn't catch that. Could you please repeat?"
            )
        except Exception as exc:  # pragma: no cover - defensive guard
            logger.error("CarePlus turn processing failed (%s)", type(exc).__name__)
            reply_text = (
                "I'm sorry, I encountered a temporary issue accessing the clinic system. "
                "Please try again in a moment."
            )

        self.session.say(reply_text, allow_interruptions=True)
        raise llm.StopResponse()


def build_voice_session(
    config: LiveKitAgentConfig,
    *,
    vad: Any | None = None,
) -> AgentSession:
    """Create an AgentSession wired with Deepgram STT, Cartesia TTS, and Silero VAD."""
    stt = deepgram.STT(
        api_key=config.deepgram_api_key,
        interim_results=True,
        punctuate=True,
    )
    tts = cartesia.TTS(
        api_key=config.cartesia_api_key,
    )
    vad_engine = vad if vad is not None else silero.VAD.load()

    return AgentSession(
        stt=stt,
        tts=tts,
        vad=vad_engine,
    )


def build_room_options() -> room_io.RoomOptions:
    """Configure room audio/text I/O with native LiveKit transcription publishing."""
    return room_io.RoomOptions(
        audio_input=True,
        audio_output=True,
        text_output=True,
        close_on_disconnect=True,
    )

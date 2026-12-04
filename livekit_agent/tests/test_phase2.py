"""Phase 2 unit tests for CarePlusVoiceAgent, session builder, and entrypoint."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest
from livekit.agents import llm

from ai_agent.models import AgentResponse, Intent
from livekit_agent.agent import entrypoint
from livekit_agent.config import ConfigurationError, LiveKitAgentConfig
from livekit_agent.session import CarePlusVoiceAgent, build_room_options, build_voice_session


def _sample_config() -> LiveKitAgentConfig:
    return LiveKitAgentConfig(
        livekit_url="wss://example.livekit.cloud",
        livekit_api_key="test-key",
        livekit_api_secret="test-secret",
        deepgram_api_key="dg-key",
        llm_api_key="llm-key",
        llm_model="gemini-2.5-flash",
        cartesia_api_key="cartesia-key",
        database_url="sqlite:///./test.db",
    )


def test_voice_agent_speaks_adapter_reply_and_stops_default_llm() -> None:
    adapter = MagicMock()
    adapter.handle_user_utterance = AsyncMock(
        return_value=AgentResponse(
            success=True,
            intent=Intent.CHECK_AVAILABILITY,
            message="Dr. Chen has openings at 10:00 AM and 2:00 PM.",
        )
    )

    agent = CarePlusVoiceAgent(session_id="room-1:user-1", adapter=adapter)
    mock_session = MagicMock()
    # Attach a mock session via Agent's internal _activity or property patch
    agent._activity = MagicMock(session=mock_session)

    turn_ctx = llm.ChatContext()
    user_msg = llm.ChatMessage(role="user", content=["What slots are open tomorrow?"])

    with pytest.raises(llm.StopResponse):
        asyncio.run(agent.on_user_turn_completed(turn_ctx, user_msg))

    adapter.handle_user_utterance.assert_awaited_once_with(
        session_id="room-1:user-1",
        utterance="What slots are open tomorrow?",
        user_id=None,
    )
    mock_session.say.assert_called_once_with(
        "Dr. Chen has openings at 10:00 AM and 2:00 PM.",
        allow_interruptions=True,
    )


def test_voice_agent_ignores_empty_utterance() -> None:
    adapter = MagicMock()
    adapter.handle_user_utterance = AsyncMock()
    agent = CarePlusVoiceAgent(session_id="room-1:user-1", adapter=adapter)
    mock_session = MagicMock()
    agent._activity = MagicMock(session=mock_session)

    turn_ctx = llm.ChatContext()
    empty_msg = llm.ChatMessage(role="user", content=["   "])

    with pytest.raises(llm.StopResponse):
        asyncio.run(agent.on_user_turn_completed(turn_ctx, empty_msg))

    adapter.handle_user_utterance.assert_not_awaited()
    mock_session.say.assert_not_called()


def test_voice_agent_handles_adapter_failure_gracefully() -> None:
    adapter = MagicMock()
    adapter.handle_user_utterance = AsyncMock(side_effect=RuntimeError("DB offline"))
    agent = CarePlusVoiceAgent(session_id="room-1:user-1", adapter=adapter)
    mock_session = MagicMock()
    agent._activity = MagicMock(session=mock_session)

    turn_ctx = llm.ChatContext()
    user_msg = llm.ChatMessage(role="user", content=["Book an appointment"])

    with pytest.raises(llm.StopResponse):
        asyncio.run(agent.on_user_turn_completed(turn_ctx, user_msg))

    mock_session.say.assert_called_once()
    spoken = mock_session.say.call_args.args[0]
    assert "temporary issue" in spoken.lower()


def test_build_voice_session_and_room_options() -> None:
    async def _check() -> None:
        cfg = _sample_config()
        fake_vad = MagicMock()
        session = build_voice_session(cfg, vad=fake_vad)
        opts = build_room_options()

        assert session.stt is not None
        assert session.tts is not None
        assert session.vad is fake_vad
        assert opts.audio_input is True
        assert opts.audio_output is True
        assert opts.text_output is True
        assert opts.close_on_disconnect is True

    asyncio.run(_check())


def test_entrypoint_raises_configuration_error_when_env_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for key in (
        "LIVEKIT_URL",
        "LIVEKIT_API_KEY",
        "LIVEKIT_API_SECRET",
        "DEEPGRAM_API_KEY",
        "LLM_API_KEY",
        "CARTESIA_API_KEY",
    ):
        monkeypatch.delenv(key, raising=False)

    mock_ctx = MagicMock()
    with pytest.raises(ConfigurationError):
        asyncio.run(entrypoint(mock_ctx))

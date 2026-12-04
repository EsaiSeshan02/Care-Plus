"""Phase 1 unit tests for LiveKit agent configuration and CarePlus adapter."""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock

import pytest

from ai_agent.models import AgentResponse, Intent
from livekit_agent.adapters.careplus_adapter import CarePlusVoiceAdapter
from livekit_agent.config import ConfigurationError, LiveKitAgentConfig


def test_config_missing_required_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "LIVEKIT_URL",
        "LIVEKIT_API_KEY",
        "LIVEKIT_API_SECRET",
        "DEEPGRAM_API_KEY",
        "LLM_API_KEY",
        "CARTESIA_API_KEY",
    ):
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(ConfigurationError) as exc_info:
        LiveKitAgentConfig.from_env()

    msg = str(exc_info.value)
    assert "LIVEKIT_URL" in msg
    assert "DEEPGRAM_API_KEY" in msg
    assert "CARTESIA_API_KEY" in msg


def test_config_loads_valid_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LIVEKIT_URL", "wss://example.livekit.cloud")
    monkeypatch.setenv("LIVEKIT_API_KEY", "test-key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "test-secret")
    monkeypatch.setenv("DEEPGRAM_API_KEY", "dg-key")
    monkeypatch.setenv("LLM_API_KEY", "llm-key")
    monkeypatch.setenv("LLM_MODEL", "gemini-2.5-flash")
    monkeypatch.setenv("CARTESIA_API_KEY", "cartesia-key")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./test.db")

    cfg = LiveKitAgentConfig.from_env()
    assert cfg.livekit_url == "wss://example.livekit.cloud"
    assert cfg.llm_model == "gemini-2.5-flash"
    assert cfg.database_url == "sqlite:///./test.db"


def test_adapter_delegates_utterance_and_merges_metadata() -> None:
    mock_service = MagicMock()
    mock_service.process_turn.return_value = AgentResponse(
        success=True,
        intent=Intent.BOOK_APPOINTMENT,
        message="Please confirm booking for 2026-12-10 at 10:00.",
        needs_confirmation=True,
    )

    adapter = CarePlusVoiceAdapter(
        agent_service=mock_service,
        default_metadata={"service_id": "svc-1", "timezone_offset": "+05:30"},
    )

    response = asyncio.run(
        adapter.handle_user_utterance(
            session_id="room-session-1",
            utterance="Book an appointment tomorrow at 10 AM",
            metadata={"time_slot_id": "slot-9"},
        )
    )

    assert response.success is True
    assert response.needs_confirmation is True
    req = mock_service.process_turn.call_args.args[0]
    assert req.session_id == "room-session-1"
    assert req.metadata == {
        "service_id": "svc-1",
        "timezone_offset": "+05:30",
        "time_slot_id": "slot-9",
    }

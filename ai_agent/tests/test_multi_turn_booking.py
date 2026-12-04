"""Regression tests for multi-turn booking state, slot preservation, and confirmations."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from ai_agent.agent import CarePlusAgent
from ai_agent.intents import extract_slots
from ai_agent.llm import LLMProvider
from ai_agent.models import ConversationRequest, Intent


def _make_agent(tool_responses: list[dict] | None = None, llm: object | None = None):
    tool_client = MagicMock()
    if tool_responses is not None:
        tool_client.call.side_effect = tool_responses
    else:
        tool_client.call.return_value = {"success": True, "message": "Done", "data": {}}
    return CarePlusAgent(tool_client=tool_client, llm=llm), tool_client


def test_standalone_patient_name_after_date_and_time() -> None:
    agent, tool_client = _make_agent(
        [{"success": True, "message": "Appointment booked.", "data": {"id": "appt-1"}}]
    )
    sid = "session-1"

    r1 = agent.process(ConversationRequest(sid, "Book an appointment tomorrow at 10 AM"))
    assert r1.intent == Intent.BOOK_APPOINTMENT
    assert r1.missing_slots == ("patient_name",)

    r2 = agent.process(ConversationRequest(sid, "Maya Lin"))
    assert r2.intent == Intent.BOOK_APPOINTMENT
    assert r2.needs_confirmation is True
    assert "Maya Lin" in r2.message
    assert "tomorrow" in r2.message
    assert "10 am" in r2.message

    r3 = agent.process(ConversationRequest(sid, "Yes, please."))
    assert r3.success is True
    assert tool_client.call.call_count == 1
    req = tool_client.call.call_args.args[0]
    assert req.parameters["patient_name"] == "Maya Lin"
    assert req.parameters["date"] == "tomorrow"
    assert req.parameters["time"] == "10 am"


def test_multiple_follow_up_turns_preserve_collected_slots() -> None:
    agent, _ = _make_agent()
    sid = "session-multi"

    r1 = agent.process(ConversationRequest(sid, "I want to schedule a visit"))
    assert r1.missing_slots == ("date", "time", "patient_name")

    r2 = agent.process(ConversationRequest(sid, "2026-12-10"))
    assert r2.missing_slots == ("time", "patient_name")

    r3 = agent.process(ConversationRequest(sid, "2:30 PM"))
    assert r3.missing_slots == ("patient_name",)

    r4 = agent.process(ConversationRequest(sid, "David Alvarez"))
    assert r4.needs_confirmation is True
    assert "David Alvarez" in r4.message
    assert "2026-12-10" in r4.message
    assert "2:30 pm" in r4.message


@pytest.mark.parametrize(
    "confirmation",
    ["Yes, please.", "Yes, go ahead.", "Sure.", "That's right.", "Absolutely."],
)
def test_natural_spoken_confirmations(confirmation: str) -> None:
    agent, tool_client = _make_agent(
        [{"success": True, "message": "Confirmed.", "data": {"id": "appt-2"}}]
    )
    sid = f"confirm-{confirmation}"

    agent.process(ConversationRequest(sid, "Book an appointment tomorrow at 9 AM"))
    agent.process(ConversationRequest(sid, "Hannah Brooks"))
    res = agent.process(ConversationRequest(sid, confirmation))

    assert res.success is True
    assert tool_client.call.call_count == 1


def test_failed_availability_lookup_does_not_erase_slots() -> None:
    agent, tool_client = _make_agent(
        [{"success": False, "message": "No slots on that date.", "error_code": "NO_SLOTS"}]
    )
    sid = "avail-fail"

    agent.process(ConversationRequest(sid, "Book an appointment tomorrow at 11 AM"))
    state = agent.store.get(sid)
    assert state.slots["date"] == "tomorrow"
    assert state.slots["time"] == "11 am"

    # Trigger a failed availability lookup while slots are collected
    r_avail = agent.process(ConversationRequest(sid, "Check availability for tomorrow"))
    assert r_avail.success is False
    assert tool_client.call.call_count == 1
    assert state.slots["date"] == "tomorrow"
    assert state.slots["time"] == "11 am"


def test_successful_availability_lookup_preserves_booking_context() -> None:
    agent, _ = _make_agent(
        [
            {
                "success": True,
                "message": "Slots available at 9:30 AM and 11:00 AM.",
                "data": {"slots": ["09:30", "11:00"]},
            }
        ]
    )
    sid = "avail-ok"

    r1 = agent.process(ConversationRequest(sid, "Check availability for 2026-12-15"))
    assert r1.success is True
    state = agent.store.get(sid)
    assert state.slots["date"] == "2026-12-15"

    r2 = agent.process(ConversationRequest(sid, "Book at 9:30 AM"))
    assert r2.intent == Intent.BOOK_APPOINTMENT
    assert r2.missing_slots == ("patient_name",)
    assert state.slots["date"] == "2026-12-15"
    assert state.slots["time"] == "9:30 am"


def test_successful_booking_resets_state() -> None:
    agent, _ = _make_agent(
        [{"success": True, "message": "Booked!", "data": {"id": "appt-99"}}]
    )
    sid = "book-reset"

    agent.process(ConversationRequest(sid, "Book an appointment tomorrow at 10 AM"))
    agent.process(ConversationRequest(sid, "Maya Lin"))
    r3 = agent.process(ConversationRequest(sid, "Sure."))

    assert r3.success is True
    state = agent.store.get(sid)
    assert state.slots == {}
    assert state.expected_slot is None
    assert state.pending_tool is None
    assert state.intent == Intent.GENERAL_ENQUIRY


def test_llm_general_enquiry_does_not_reset_active_booking_flow() -> None:
    mock_llm = MagicMock()
    mock_llm.classify_and_extract.return_value = {
        "intent": "GENERAL_ENQUIRY",
        "slots": {},
        "confidence": 0.4,
    }
    agent, _ = _make_agent(llm=mock_llm)
    sid = "llm-followup"

    # First turn sets active booking intent (with LLM returning GENERAL_ENQUIRY,
    # deterministic classify_intent still classifies BOOK_APPOINTMENT if LLM wasn't overridden;
    # here let's simulate turn 1 with deterministic intent, then turn 2 where LLM returns GENERAL_ENQUIRY)
    mock_llm.classify_and_extract.side_effect = [
        None,
        {"intent": "GENERAL_ENQUIRY", "slots": {}, "confidence": 0.4},
    ]

    r1 = agent.process(ConversationRequest(sid, "Book an appointment tomorrow at 10 AM"))
    assert r1.intent == Intent.BOOK_APPOINTMENT
    assert r1.missing_slots == ("patient_name",)

    r2 = agent.process(ConversationRequest(sid, "Maya Lin"))
    assert r2.intent == Intent.BOOK_APPOINTMENT
    assert r2.needs_confirmation is True
    assert "Maya Lin" in r2.message


def test_llm_provider_accepts_project_and_prefixed_env_vars(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("CARE_PLUS_LLM_API_KEY", raising=False)
    monkeypatch.delenv("CARE_PLUS_LLM_MODEL", raising=False)
    monkeypatch.setenv("LLM_API_KEY", "proj-llm-key")
    monkeypatch.setenv("LLM_MODEL", "gemini-2.5-flash")

    provider = LLMProvider()
    assert provider.api_key == "proj-llm-key"
    assert provider.model == "gemini-2.5-flash"


@pytest.mark.parametrize(
    ("utterance", "expected_date", "expected_time"),
    [
        ("tomorrow, and the time is ten AM", "tomorrow", "10 am"),
        ("tomorrow at nine thirty AM", "tomorrow", "9:30 am"),
        ("I prefer two PM", None, "2 pm"),
        ("ten oh five PM", None, "10:05 pm"),
        ("twelve oh five PM", None, "12:05 pm"),
        ("noon", None, "12:00 pm"),
        ("midnight", None, "12:00 am"),
    ],
)
def test_spoken_time_extraction_variants(
    utterance: str, expected_date: str | None, expected_time: str
) -> None:
    slots = extract_slots(utterance)
    assert slots.get("time") == expected_time
    assert slots.get("date") == expected_date


def test_ordinary_number_words_are_not_extracted_as_time() -> None:
    slots = extract_slots("I need two appointments for ten people")
    assert "time" not in slots


def test_reproduction_transcript_retains_date_and_spoken_time() -> None:
    agent, _ = _make_agent()
    sid = "repro-spoken-time"

    r1 = agent.process(ConversationRequest(sid, "I want to book an appointment"))
    assert r1.missing_slots == ("date", "time", "patient_name")

    r2 = agent.process(ConversationRequest(sid, "The preferred days."))
    assert r2.intent == Intent.BOOK_APPOINTMENT
    assert r2.missing_slots == ("date", "time", "patient_name")

    r3 = agent.process(ConversationRequest(sid, "tomorrow, and the time is ten AM."))
    assert r3.intent == Intent.BOOK_APPOINTMENT
    assert r3.missing_slots == ("patient_name",)

    state = agent.store.get(sid)
    assert state.slots["date"] == "tomorrow"
    assert state.slots["time"] == "10 am"
    # Original user text is preserved in conversation history
    assert state.history[-2] == ("user", "tomorrow, and the time is ten AM.")


def test_spoken_month_day_and_name_is_prefix() -> None:
    agent, _ = _make_agent()
    sid = "repro-december-akash"

    r1 = agent.process(ConversationRequest(sid, "Book an appointment"))
    assert r1.missing_slots == ("date", "time", "patient_name")

    r2 = agent.process(
        ConversationRequest(
            sid,
            "Preferred time is ten AM, and the appointment date is fifth of December.",
        )
    )
    assert r2.missing_slots == ("patient_name",)
    state = agent.store.get(sid)
    assert state.slots["time"] == "10 am"
    assert state.slots["date"].endswith("-12-05")

    r3 = agent.process(ConversationRequest(sid, "Name is Akash."))
    assert r3.needs_confirmation is True
    assert state.slots["patient_name"] == "Akash"


def test_month_day_variations() -> None:
    assert extract_slots("December 5, 2026")["date"] == "2026-12-05"
    assert extract_slots("5th of December 2026")["date"] == "2026-12-05"
    assert extract_slots("Dec 12, 2026")["date"] == "2026-12-12"


def test_service_context_required_captures_followup_service_name() -> None:
    agent, tool_client = _make_agent(
        [
            {
                "success": False,
                "message": "Please provide the service before booking; the agent does not choose one automatically",
                "error_code": "SERVICE_CONTEXT_REQUIRED",
            },
            {
                "success": True,
                "message": "Appointment booked successfully",
                "data": {"appointment_id": "appt-123", "status": "confirmed"},
            },
        ]
    )
    sid = "repro-service-loop"

    agent.process(ConversationRequest(sid, "Book an appointment tomorrow at 10 AM"))
    agent.process(ConversationRequest(sid, "Akash"))
    r_fail = agent.process(ConversationRequest(sid, "Yes."))
    assert r_fail.success is False
    assert r_fail.error_code == "SERVICE_CONTEXT_REQUIRED"

    r_svc = agent.process(ConversationRequest(sid, "General consultation."))
    assert r_svc.needs_confirmation is True
    assert agent.store.get(sid).slots["service_name"] == "General consultation"

    r_ok = agent.process(ConversationRequest(sid, "Yes."))
    assert r_ok.success is True
    second_call_req = tool_client.call.call_args_list[1].args[0]
    assert second_call_req.parameters["service_name"] == "General consultation"
    assert second_call_req.parameters["patient_name"] == "Akash"

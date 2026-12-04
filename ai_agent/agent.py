from __future__ import annotations

import uuid
from typing import Any, Mapping, Protocol

from .context import ConversationStore
from .intents import (
    classify_intent,
    extract_expected_slot,
    extract_slots,
    is_affirmative,
    is_negative,
)
from .llm import LLMProvider
from .models import AgentResponse, ConversationRequest, Intent, ToolRequest, ToolResult


class ToolClient(Protocol):
    """Interface implemented later by the backend tool integration."""

    def call(self, request: ToolRequest) -> Mapping[str, Any]:
        """Call a backend tool and return its JSON response envelope."""
        ...


class CarePlusAgent:
    """Coordinates conversation state and tool execution."""

    MUTATING_INTENTS = {
        Intent.BOOK_APPOINTMENT,
        Intent.RESCHEDULE_APPOINTMENT,
        Intent.CANCEL_APPOINTMENT,
    }

    REQUIRED_SLOTS = {
        Intent.BOOK_APPOINTMENT: ("date", "time", "patient_name"),
        Intent.CHECK_AVAILABILITY: ("date",),
        Intent.RESCHEDULE_APPOINTMENT: ("appointment_id", "date", "time"),
        Intent.CANCEL_APPOINTMENT: ("appointment_id",),
    }

    def __init__(
        self,
        tool_client: ToolClient,
        llm: LLMProvider | None = None,
        store: ConversationStore | None = None,
    ) -> None:
        self.tool_client = tool_client
        self.llm = llm or LLMProvider()
        self.store = store or ConversationStore()

    def process(self, request: ConversationRequest) -> AgentResponse:
        if not request.session_id.strip():
            return AgentResponse(False, Intent.GENERAL_ENQUIRY, "A valid session ID is required.",
                                  error_code="INVALID_SESSION")
        message = request.message.strip()
        if not message:
            return AgentResponse(False, Intent.GENERAL_ENQUIRY, "Please provide a message.",
                                  error_code="INVALID_INPUT")

        state = self.store.get(request.session_id)
        state.add_turn("user", message)

        if state.pending_tool:
            if is_negative(message):
                state.pending_tool = None
                state.expected_slot = None
                state.slots.clear()
                state.intent = Intent.GENERAL_ENQUIRY
                state.add_turn("assistant", "The appointment action was cancelled.")
                return AgentResponse(True, state.intent, "The action was cancelled.")
            if not is_affirmative(message):
                return AgentResponse(
                    True,
                    state.intent,
                    "Please confirm with 'yes' or decline with 'no' before I continue.",
                    needs_confirmation=True,
                )
            return self._execute_pending(state)

        follow_up = (
            state.expected_slot is not None
            or (
                state.intent in self.REQUIRED_SLOTS
                and (
                    bool(state.slots)
                    or any(
                        slot not in state.slots
                        for slot in self.REQUIRED_SLOTS[state.intent]
                    )
                )
            )
        )
        intent = classify_intent(message)

        # LLM classification is enhancement, not a requirement. Deterministic
        # intent rules remain the safe fallback when configuration or network fails.
        llm_result = self.llm.classify_and_extract(message, state.history_text())
        if llm_result:
            try:
                intent = Intent(str(llm_result["intent"]).upper())
            except (KeyError, ValueError):
                pass
            slots = llm_result.get("slots")
            if isinstance(slots, Mapping):
                clean_slots = {
                    key: value
                    for key, value in slots.items()
                    if key in {"date", "time", "appointment_id", "patient_name", "service_name", "notes"}
                    and isinstance(value, (str, int, float))
                    and str(value).strip()
                }
                state.slots.update(clean_slots)

        if follow_up and intent == Intent.GENERAL_ENQUIRY:
            intent = state.intent

        state.intent = intent
        if state.expected_slot:
            state.slots.update(extract_expected_slot(message, state.expected_slot))
        state.slots.update(extract_slots(message))
        state.expected_slot = None

        if intent == Intent.HUMAN_HANDOFF:
            response = AgentResponse(
                True,
                intent,
                "I can connect you with a human agent. Please remain available while they join.",
                data={"handoff": "requested"},
            )
            state.add_turn("assistant", response.message)
            return response

        if intent == Intent.GENERAL_ENQUIRY:
            response = AgentResponse(
                True,
                intent,
                "I can help with booking, availability, rescheduling, cancellation, or a human handoff.",
            )
            state.add_turn("assistant", response.message)
            return response

        missing = tuple(
            slot for slot in self.REQUIRED_SLOTS.get(intent, ())
            if not state.slots.get(slot)
        )
        if missing:
            state.expected_slot = missing[0]
            prompt = self._missing_slot_prompt(intent, missing)
            response = AgentResponse(
                True,
                intent,
                prompt,
                needs_confirmation=False,
                missing_slots=missing,
            )
            state.add_turn("assistant", response.message)
            return response

        tool_name = {
            Intent.BOOK_APPOINTMENT: "book_appointment",
            Intent.CHECK_AVAILABILITY: "check_availability",
            Intent.RESCHEDULE_APPOINTMENT: "reschedule_appointment",
            Intent.CANCEL_APPOINTMENT: "cancel_appointment",
        }[intent]

        idempotency_key = None
        if intent in self.MUTATING_INTENTS:
            idempotency_key = f"care-plus:{request.session_id}:{intent.value}:{uuid.uuid4()}"

        pending = ToolRequest(tool_name, dict(state.slots), idempotency_key)
        if intent in self.MUTATING_INTENTS:
            state.pending_tool = pending
            summary = self._action_summary(intent, state.slots)
            response = AgentResponse(
                True,
                intent,
                f"{summary} Shall I confirm this?",
                data={"pending_action": True},
                needs_confirmation=True,
                missing_slots=(),
            )
            state.add_turn("assistant", response.message)
            return response
        return self._execute_tool(state, pending)

    def _execute_pending(self, state: Any) -> AgentResponse:
        pending = state.pending_tool
        state.pending_tool = None
        if pending is None:
            return AgentResponse(False, state.intent, "There is no pending action.",
                                  error_code="NO_PENDING_ACTION")
        return self._execute_tool(state, pending)

    def _execute_tool(self, state: Any, request: ToolRequest) -> AgentResponse:
        try:
            result = ToolResult.from_response(dict(self.tool_client.call(request)))
        except (TimeoutError, ConnectionError):
            response = AgentResponse(
                False,
                state.intent,
                "The appointment service did not respond in time. Please try again.",
                error_code="SERVICE_TIMEOUT",
            )
        except Exception:
            response = AgentResponse(
                False,
                state.intent,
                "The appointment service could not complete the request.",
                error_code="SERVICE_ERROR",
            )
        else:
            if result.success:
                response = AgentResponse(
                    True,
                    state.intent,
                    result.message,
                    data=result.data,
                )
                if state.intent in self.MUTATING_INTENTS:
                    state.slots.clear()
                    state.expected_slot = None
                    state.intent = Intent.GENERAL_ENQUIRY
            else:
                error_code = result.error_code or "TOOL_ERROR"
                if error_code in {"SERVICE_CONTEXT_REQUIRED", "SERVICE_NOT_FOUND"}:
                    state.slots.pop("service_name", None)
                    state.expected_slot = "service_name"
                elif error_code in {"EXPLICIT_DATE_REQUIRED"}:
                    state.expected_slot = "date"
                elif error_code in {"INVALID_TIME", "TIME_SLOT_NOT_FOUND", "TIME_SLOT_CONTEXT_REQUIRED"}:
                    state.expected_slot = "time"
                response = AgentResponse(
                    False,
                    state.intent,
                    result.message,
                    data=result.data,
                    error_code=error_code,
                )
        state.pending_tool = None
        state.add_turn("assistant", response.message)
        return response

    @staticmethod
    def _missing_slot_prompt(intent: Intent, missing: tuple[str, ...]) -> str:
        labels = {
            "date": "the appointment date",
            "time": "the preferred time",
            "patient_name": "the patient's name",
            "appointment_id": "the appointment ID",
        }
        needed = ", ".join(labels.get(slot, slot) for slot in missing)
        return f"To {intent.value.lower().replace('_', ' ')}, please provide {needed}."

    @staticmethod
    def _action_summary(intent: Intent, slots: Mapping[str, Any]) -> str:
        if intent == Intent.BOOK_APPOINTMENT:
            return (
                f"I will book an appointment for {slots.get('patient_name')} "
                f"on {slots.get('date')} at {slots.get('time')}."
            )
        if intent == Intent.RESCHEDULE_APPOINTMENT:
            return (
                f"I will reschedule appointment {slots.get('appointment_id')} "
                f"to {slots.get('date')} at {slots.get('time')}."
            )
        return f"I will cancel appointment {slots.get('appointment_id')}."

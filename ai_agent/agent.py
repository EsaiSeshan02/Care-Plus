from __future__ import annotations

import uuid
from typing import Any, Mapping, Protocol

<<<<<<< HEAD
from knowledge_base import LocalKnowledgeBase

from .context import ConversationStore
from .intents import classify_intent, extract_slots, is_affirmative, is_greeting, is_negative
=======
from .context import ConversationStore
from .intents import (
    classify_intent,
    extract_expected_slot,
    extract_slots,
    is_affirmative,
    is_negative,
)
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
from .llm import LLMProvider
from .models import AgentResponse, ConversationRequest, Intent, ToolRequest, ToolResult


class ToolClient(Protocol):
<<<<<<< HEAD
    """Interface implemented by the backend database tool adapter."""
=======
    """Interface implemented later by the backend tool integration."""
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

    def call(self, request: ToolRequest) -> Mapping[str, Any]:
        """Call a backend tool and return its JSON response envelope."""
        ...


class CarePlusAgent:
<<<<<<< HEAD
    """Coordinates natural reception conversation, knowledge retrieval, and deterministic tools."""
=======
    """Coordinates conversation state and tool execution."""
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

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
<<<<<<< HEAD
        knowledge_base: LocalKnowledgeBase | None = None,
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    ) -> None:
        self.tool_client = tool_client
        self.llm = llm or LLMProvider()
        self.store = store or ConversationStore()
<<<<<<< HEAD
        self.knowledge_base = knowledge_base or LocalKnowledgeBase.from_environment()

    def process(self, request: ConversationRequest) -> AgentResponse:
        if not request.session_id.strip():
            return AgentResponse(
                False,
                Intent.GENERAL_ENQUIRY,
                "A valid session ID is required.",
                error_code="INVALID_SESSION",
            )
        message = request.message.strip()
        if not message:
            return AgentResponse(
                False,
                Intent.GENERAL_ENQUIRY,
                "Please provide a message.",
                error_code="INVALID_INPUT",
            )
=======

    def process(self, request: ConversationRequest) -> AgentResponse:
        if not request.session_id.strip():
            return AgentResponse(False, Intent.GENERAL_ENQUIRY, "A valid session ID is required.",
                                  error_code="INVALID_SESSION")
        message = request.message.strip()
        if not message:
            return AgentResponse(False, Intent.GENERAL_ENQUIRY, "Please provide a message.",
                                  error_code="INVALID_INPUT")
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

        state = self.store.get(request.session_id)
        state.add_turn("user", message)

        if state.pending_tool:
            if is_negative(message):
                state.pending_tool = None
<<<<<<< HEAD
                state.slots.clear()
                reply = "No problem — I have cancelled that pending action. How else may I help you?"
                state.add_turn("assistant", reply)
                return AgentResponse(True, state.intent, reply)
=======
                state.expected_slot = None
                state.slots.clear()
                state.intent = Intent.GENERAL_ENQUIRY
                state.add_turn("assistant", "The appointment action was cancelled.")
                return AgentResponse(True, state.intent, "The action was cancelled.")
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            if not is_affirmative(message):
                return AgentResponse(
                    True,
                    state.intent,
<<<<<<< HEAD
                    "Please confirm with 'yes' or decline with 'no' before I proceed.",
=======
                    "Please confirm with 'yes' or decline with 'no' before I continue.",
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                    needs_confirmation=True,
                )
            return self._execute_pending(state)

<<<<<<< HEAD
        if is_greeting(message):
            reply = (
                "Hello! Welcome to Care Plus. How may I help you today? "
                "I can check doctor schedules, find available appointment slots, book or manage visits, "
                "or answer clinic questions."
            )
            state.add_turn("assistant", reply)
            return AgentResponse(True, Intent.GENERAL_ENQUIRY, reply)

        extracted = extract_slots(message)
        prior_intent = state.intent
        follow_up = prior_intent in self.REQUIRED_SLOTS and (
            bool(state.slots)
            or any(slot not in state.slots for slot in self.REQUIRED_SLOTS[prior_intent])
        )

        intent = classify_intent(message)
        if follow_up and intent == Intent.GENERAL_ENQUIRY and (
            extracted or any(k in extracted for k in ("date", "time", "time_window", "after_time", "patient_name"))
        ):
            intent = prior_intent
        elif follow_up and intent == Intent.CHECK_AVAILABILITY and prior_intent == Intent.BOOK_APPOINTMENT:
            # Patient continuing a booking flow by specifying evening/tomorrow/after 5
            if any(k in extracted for k in ("time_window", "after_time", "date")):
                intent = Intent.BOOK_APPOINTMENT

=======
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
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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
<<<<<<< HEAD
                    if key
                    in {
                        "date",
                        "time",
                        "appointment_id",
                        "patient_name",
                        "notes",
                        "specialization",
                        "doctor_query",
                        "time_window",
                    }
=======
                    if key in {"date", "time", "appointment_id", "patient_name", "notes"}
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                    and isinstance(value, (str, int, float))
                    and str(value).strip()
                }
                state.slots.update(clean_slots)

<<<<<<< HEAD
        state.intent = intent
        state.slots.update(extracted)

        if intent == Intent.EMERGENCY_ALERT:
            return self._handle_emergency(state)

        if intent == Intent.HUMAN_HANDOFF:
            return self._handle_handoff(state, message)

        if intent == Intent.DOCTOR_ENQUIRY:
            return self._handle_doctor_enquiry(state)

        if intent == Intent.GENERAL_ENQUIRY:
            response = self._general_enquiry_response(message)
            state.add_turn("assistant", response.message)
            return response

        # If booking flow has a specialization/doctor_query or time_window/after_time or earliest,
        # check availability from DB first instead of demanding an exact HH:MM before showing slots!
        if intent == Intent.BOOK_APPOINTMENT and (
            not state.slots.get("time")
            and (
                state.slots.get("time_window")
                or state.slots.get("after_time")
                or state.slots.get("earliest")
                or (
                    (state.slots.get("specialization") or state.slots.get("doctor_query"))
                    and state.slots.get("date")
                )
            )
        ):
            return self._check_availability_and_guide(state, intent)

        if intent == Intent.CHECK_AVAILABILITY and (
            state.slots.get("earliest")
            or state.slots.get("date")
            or state.slots.get("specialization")
            or state.slots.get("doctor_query")
        ):
            return self._check_availability_and_guide(state, intent)

        # If patient started a booking with specialization/doctor only (no date yet), look up doctors first
        if (
            intent == Intent.BOOK_APPOINTMENT
            and not state.slots.get("date")
            and (state.slots.get("specialization") or state.slots.get("doctor_query"))
        ):
            return self._doctor_booking_guidance(state)
=======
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
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

        missing = tuple(
            slot for slot in self.REQUIRED_SLOTS.get(intent, ())
            if not state.slots.get(slot)
        )
        if missing:
<<<<<<< HEAD
=======
            state.expected_slot = missing[0]
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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

<<<<<<< HEAD
    def _handle_emergency(self, state: Any) -> AgentResponse:
        clinic_info = self._safe_tool_call("get_clinic_info", {})
        emergency_contact = None
        if clinic_info and clinic_info.success:
            emergency_contact = clinic_info.data.get("emergency_phone")
        contact_line = (
            f" You may also reach our clinic emergency desk at {emergency_contact}."
            if emergency_contact
            else ""
        )
        reply = (
            "If this is a medical emergency (such as chest pain, difficulty breathing, or severe bleeding), "
            "please call local emergency services (911) or go to the nearest emergency room immediately."
            f"{contact_line}"
        )
        state.add_turn("assistant", reply)
        return AgentResponse(
            True,
            Intent.EMERGENCY_ALERT,
            reply,
            data={"emergency": True, "emergency_phone": emergency_contact},
        )

    def _handle_handoff(self, state: Any, reason: str) -> AgentResponse:
        result = self._safe_tool_call(
            "request_human_handoff",
            {
                "reason": reason,
                "patient_name": state.slots.get("patient_name"),
            },
        )
        handoff_id = result.data.get("handoff_id") if result and result.success else None
        reply = (
            "I have notified our Care Plus reception staff to assist you personally. "
            "Please remain available while a team member joins."
        )
        state.add_turn("assistant", reply)
        return AgentResponse(
            True,
            Intent.HUMAN_HANDOFF,
            reply,
            data={"handoff": "requested", **({"handoff_id": handoff_id} if handoff_id else {})},
        )

    def _handle_doctor_enquiry(self, state: Any) -> AgentResponse:
        params = {
            k: state.slots[k]
            for k in ("specialization", "doctor_query", "date")
            if state.slots.get(k)
        }
        result = self._safe_tool_call("query_doctors", params)
        if result is None or not result.success:
            return AgentResponse(
                False,
                Intent.DOCTOR_ENQUIRY,
                result.message if result else "I could not look up doctor schedules right now.",
                error_code=result.error_code if result else "SERVICE_ERROR",
            )
        doctors = result.data.get("doctors") or []
        if not doctors:
            reply = (
                "I couldn't find an active doctor matching that filter in the Care Plus directory. "
                "Would you like to check another specialty or speak with our reception staff?"
            )
            state.add_turn("assistant", reply)
            return AgentResponse(True, Intent.DOCTOR_ENQUIRY, reply, data={"doctors": []})

        lines = []
        for doc in doctors[:5]:
            days = ", ".join(doc.get("available_days") or [])
            brk = (
                f" (break {doc['break_start']}–{doc['break_end']})"
                if doc.get("break_start") and doc.get("break_end")
                else ""
            )
            lines.append(
                f"• {doc['full_name']} ({doc['specialization']}) — {doc['start_time']} to {doc['end_time']}{brk}; Days: {days or 'Check schedule'}"
            )
        reply = "Here are the matching Care Plus doctors and their consultation hours:\n" + "\n".join(lines)
        state.add_turn("assistant", reply)
        return AgentResponse(True, Intent.DOCTOR_ENQUIRY, reply, data={"doctors": doctors})

    def _doctor_booking_guidance(self, state: Any) -> AgentResponse:
        params = {
            k: state.slots[k]
            for k in ("specialization", "doctor_query")
            if state.slots.get(k)
        }
        result = self._safe_tool_call("query_doctors", params)
        if result and result.success and result.data.get("doctors"):
            doctors = result.data["doctors"]
            first = doctors[0]
            state.slots.setdefault("doctor_id", first["id"])
            if first.get("service_ids"):
                state.slots.setdefault("service_id", first["service_ids"][0])
            days = ", ".join(first.get("available_days") or [])
            reply = (
                f"Certainly! {first['full_name']} ({first['specialization']}) is available on {days} "
                f"from {first['start_time']} to {first['end_time']}. Which date and time would you prefer?"
            )
            state.add_turn("assistant", reply)
            return AgentResponse(
                True,
                Intent.BOOK_APPOINTMENT,
                reply,
                data={"doctors": doctors},
                missing_slots=("date", "time"),
            )
        reply = "I can help with your booking. Please tell me which date, time, and service you prefer."
        state.add_turn("assistant", reply)
        return AgentResponse(True, Intent.BOOK_APPOINTMENT, reply, missing_slots=("date", "time"))

    def _check_availability_and_guide(self, state: Any, intent: Intent) -> AgentResponse:
        request = ToolRequest("check_availability", dict(state.slots))
        result = self._safe_tool_call(request.tool, request.parameters)
        if result is None or not result.success:
            msg = result.message if result else "The availability service is temporarily unavailable."
            code = result.error_code if result else "SERVICE_ERROR"
            state.add_turn("assistant", msg)
            return AgentResponse(False, intent, msg, error_code=code)

        slots = result.data.get("slots") or []
        if not slots:
            reply = (
                "No open appointment slots match that request. Note that a doctor may be on duty "
                "while individual slots are already booked. Would you like to check another date or time?"
            )
            state.add_turn("assistant", reply)
            return AgentResponse(True, intent, reply, data={"slots": []})

        preview = []
        for s in slots[:5]:
            doc_label = f" with {s['doctor_name']}" if s.get("doctor_name") else ""
            preview.append(f"• {s['service_name']}{doc_label} at {s['starts_at']}")
        if intent == Intent.BOOK_APPOINTMENT:
            first_slot = slots[0]
            state.slots.setdefault("service_id", first_slot["service_id"])
            if first_slot.get("doctor_id"):
                state.slots.setdefault("doctor_id", first_slot["doctor_id"])
            reply = (
                "I found these open appointment slots:\n"
                + "\n".join(preview)
                + "\nPlease tell me which time works for you and the patient's name to proceed."
            )
        else:
            reply = "Here are the available appointment slots from our live schedule:\n" + "\n".join(preview)
        state.add_turn("assistant", reply)
        return AgentResponse(True, intent, reply, data={"slots": slots})

    def _safe_tool_call(self, tool: str, parameters: dict[str, Any]) -> ToolResult | None:
        try:
            raw = self.tool_client.call(ToolRequest(tool, parameters))
            return ToolResult.from_response(dict(raw))
        except Exception:
            return None

    def _general_enquiry_response(self, question: str) -> AgentResponse:
        capabilities = "I can help with booking, availability, doctor schedules, rescheduling, cancellation, or a human handoff."
        if self.knowledge_base is None:
            return AgentResponse(
                True,
                Intent.GENERAL_ENQUIRY,
                f"{capabilities} I don't have approved clinic information configured to answer healthcare questions.",
                data={"sources": []},
            )

        excerpts = self.knowledge_base.search(question)
        if not excerpts:
            return AgentResponse(
                True,
                Intent.GENERAL_ENQUIRY,
                "I couldn't find that information in the approved clinic documents. Please contact the clinic for help.",
                data={"sources": []},
            )

        source_data = [{"source": item.source, "text": item.text} for item in excerpts]
        answer = self.llm.answer_from_sources(question, source_data)
        if answer is None:
            answer = (
                "Here is what I found in our approved Care Plus clinic information:\n"
                + "\n".join(f"{item.text} (Source: {item.source})" for item in excerpts)
            )
        return AgentResponse(
            True,
            Intent.GENERAL_ENQUIRY,
            answer,
            data={"sources": [{"source": item.source} for item in excerpts]},
        )

=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    def _execute_pending(self, state: Any) -> AgentResponse:
        pending = state.pending_tool
        state.pending_tool = None
        if pending is None:
<<<<<<< HEAD
            return AgentResponse(
                False,
                state.intent,
                "There is no pending action.",
                error_code="NO_PENDING_ACTION",
            )
=======
            return AgentResponse(False, state.intent, "There is no pending action.",
                                  error_code="NO_PENDING_ACTION")
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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
<<<<<<< HEAD
=======
                if state.intent in self.MUTATING_INTENTS:
                    state.slots.clear()
                    state.expected_slot = None
                    state.intent = Intent.GENERAL_ENQUIRY
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            else:
                response = AgentResponse(
                    False,
                    state.intent,
                    result.message,
                    data=result.data,
                    error_code=result.error_code or "TOOL_ERROR",
                )
<<<<<<< HEAD
            state.slots.clear()
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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

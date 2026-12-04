<<<<<<< HEAD
"""Adapters between the conversational AI agent protocol and database-backed services."""
=======
"""Adapters between the existing agent protocol and database-backed services."""
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

from __future__ import annotations

import logging
import re
import time
from contextvars import ContextVar
<<<<<<< HEAD
from datetime import date, datetime, time as time_type, timedelta, timezone, tzinfo
=======
from datetime import date, datetime, time as time_type, timedelta, timezone
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
from typing import Any, Mapping
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from ai_agent import CarePlusAgent
from ai_agent.models import ConversationRequest, ToolRequest
from database import SessionLocal, session_scope
<<<<<<< HEAD
from database.models import (
    Appointment,
    Conversation,
    HandoffRequest,
    TimeSlot,
    ToolExecutionLog,
    User,
)
=======
from database.models import Conversation, TimeSlot, ToolExecutionLog, User
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

from ..errors import BackendError
from ..schemas import AppointmentCreate, AvailabilityQuery
from .availability import find_available_slots
<<<<<<< HEAD
from .booking import cancel_appointment, create_appointment, get_appointment, reschedule_appointment
from .clinic_service import get_clinic_profile, list_doctors, serialize_doctor
from .knowledge_service import build_clinic_knowledge_base
=======
from .booking import cancel_appointment, create_appointment, reschedule_appointment
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

logger = logging.getLogger(__name__)

_AGENT_CONTEXT: ContextVar[dict[str, Any] | None] = ContextVar("care_plus_agent_context", default=None)
_AGENT_METADATA_KEYS = {
    "service_id",
<<<<<<< HEAD
    "doctor_id",
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    "time_slot_id",
    "user_id",
    "start_at",
    "end_at",
    "timezone_offset",
}
_DATE_ONLY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _failure(message: str, error_code: str) -> dict[str, Any]:
    return {"success": False, "message": message, "error_code": error_code}


<<<<<<< HEAD
def _appointment_success(appointment: Appointment, message: str) -> dict[str, Any]:
    slot = appointment.time_slot
    service = appointment.service
    doctor = appointment.doctor or slot.doctor
    return {
        "success": True,
        "message": message,
        "data": {
            "appointment_id": appointment.id,
            "status": appointment.status,
            "service_id": appointment.service_id,
            "service_name": service.name,
            "doctor_id": appointment.doctor_id or slot.doctor_id,
            "doctor_name": doctor.full_name if doctor else None,
            "time_slot_id": appointment.time_slot_id,
            "starts_at": slot.starts_at.isoformat(),
            "ends_at": slot.ends_at.isoformat(),
        },
    }


def _timezone_from_offset(timezone_offset: str | None) -> tzinfo:
    if not timezone_offset:
        raise BackendError(
            422,
            "TIMEZONE_REQUIRED",
            "Provide an explicit timezone offset or select an existing time slot",
        )
    try:
        offset_value = datetime.fromisoformat(f"2000-01-01T00:00:00{timezone_offset}")
    except ValueError as exc:
        raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must be an ISO 8601 offset") from exc
    if offset_value.tzinfo is None or offset_value.utcoffset() is None:
        raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must include an offset")
    return offset_value.tzinfo


=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
def _slot_id_from_date_time(
    session: Session,
    service_id: str,
    date_text: str,
    time_text: str,
    timezone_offset: str | None,
<<<<<<< HEAD
    doctor_id: str | None = None,
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
) -> str:
    if not _DATE_ONLY.fullmatch(date_text):
        raise BackendError(
            422,
            "EXPLICIT_DATE_REQUIRED",
            "Please provide a calendar date and explicit service/time-slot context",
        )
    date_value = date.fromisoformat(date_text)
    parsed_time: time_type | None = None
    for pattern in ("%H:%M", "%I %p", "%I:%M %p"):
        try:
            parsed_time = datetime.strptime(time_text.strip().upper(), pattern).time()
            break
        except ValueError:
            continue
    if parsed_time is None:
        raise BackendError(422, "INVALID_TIME", "The requested appointment time is invalid")

<<<<<<< HEAD
    offset = _timezone_from_offset(timezone_offset)
    requested_start = datetime.combine(date_value, parsed_time, tzinfo=offset).astimezone(timezone.utc)
    stmt = select(TimeSlot).where(
        TimeSlot.service_id == service_id,
        TimeSlot.starts_at == requested_start,
    )
    if doctor_id:
        stmt = stmt.where(TimeSlot.doctor_id == doctor_id)
    slot = session.scalar(stmt)
=======
    offset = timezone.utc
    if timezone_offset:
        try:
            offset_value = datetime.fromisoformat(f"2000-01-01T00:00:00{timezone_offset}")
        except ValueError as exc:
            raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must be an ISO 8601 offset") from exc
        if offset_value.tzinfo is None:
            raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must include an offset")
        offset = offset_value.tzinfo

    requested_start = datetime.combine(date_value, parsed_time, tzinfo=offset).astimezone(timezone.utc)
    slot = session.scalar(
        select(TimeSlot).where(
            TimeSlot.service_id == service_id,
            TimeSlot.starts_at == requested_start,
        )
    )
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    if slot is None:
        raise BackendError(404, "TIME_SLOT_NOT_FOUND", "No configured time slot matches that date and time")
    return slot.id


class DatabaseToolClient:
    """Implements the agent's documented ``ToolClient.call`` contract."""

    def __init__(self, session_factory: sessionmaker[Session] = SessionLocal) -> None:
        self.session_factory = session_factory

    def call(self, request: ToolRequest) -> Mapping[str, Any]:
        context = _AGENT_CONTEXT.get()
        if context is None:
            return _failure("Agent session context is required", "AGENT_CONTEXT_REQUIRED")
        session_id = str(context["session_id"])
        metadata = context.get("metadata", {})
        parameters = dict(request.parameters)
        for key in _AGENT_METADATA_KEYS:
            if key not in parameters and key in metadata:
                parameters[key] = metadata[key]
        started = time.monotonic()

        try:
            with session_scope(self.session_factory) as session:
                if request.idempotency_key:
                    prior = session.scalar(
                        select(ToolExecutionLog).where(
                            ToolExecutionLog.idempotency_key == request.idempotency_key
                        )
                    )
                    if prior is not None and prior.result is not None:
                        return dict(prior.result)

                try:
                    result = self._dispatch(session, request, parameters, context)
                except BackendError as exc:
                    result = _failure(exc.message, exc.error_code)
                except (TypeError, ValueError):
                    result = _failure("The tool request contains invalid values", "INVALID_TOOL_REQUEST")

                session.add(
                    ToolExecutionLog(
                        session_id=session_id,
                        tool_name=request.tool,
                        parameters={"field_names": sorted(parameters)},
                        result=dict(result),
                        success=bool(result.get("success")),
                        error_code=result.get("error_code"),
                        idempotency_key=request.idempotency_key,
                        duration_ms=max(0, int((time.monotonic() - started) * 1000)),
                    )
                )
            return result
        except SQLAlchemyError as exc:
            logger.error("Agent tool database operation failed (%s)", type(exc).__name__)
            return _failure("The appointment service is temporarily unavailable", "DATABASE_ERROR")

    def _dispatch(
        self,
        session: Session,
        request: ToolRequest,
        parameters: dict[str, Any],
        context: dict[str, Any],
    ) -> dict[str, Any]:
<<<<<<< HEAD
        if request.tool == "query_doctors":
            day_name: str | None = None
            date_text = str(parameters.get("date", "")).strip()
            if _DATE_ONLY.fullmatch(date_text):
                day_name = date.fromisoformat(date_text).strftime("%A")
            doctors = list_doctors(
                session,
                specialization=parameters.get("specialization"),
                available_day=day_name,
                query=parameters.get("doctor_query"),
            )
            return {
                "success": True,
                "message": "Doctors retrieved",
                "data": {"doctors": [serialize_doctor(doc).model_dump(mode="json") for doc in doctors]},
            }

        if request.tool == "get_clinic_info":
            profile = get_clinic_profile(session)
            if profile is None:
                return {"success": True, "message": "No clinic profile configured", "data": {}}
            return {
                "success": True,
                "message": "Clinic profile retrieved",
                "data": {
                    "name": profile.name,
                    "opening_hours": profile.opening_hours,
                    "weekly_holidays": profile.weekly_holidays,
                    "address": profile.address,
                    "phone": profile.phone,
                    "emergency_phone": profile.emergency_phone,
                    "email": profile.email,
                },
            }

        if request.tool == "request_human_handoff":
            handoff = HandoffRequest(
                session_id=str(context["session_id"]),
                user_id=parameters.get("user_id") or context.get("user_id"),
                patient_name=parameters.get("patient_name"),
                reason=str(parameters.get("reason") or "Patient requested human assistance"),
                status="open",
            )
            session.add(handoff)
            session.flush()
            return {
                "success": True,
                "message": "Human handoff requested",
                "data": {"handoff_id": handoff.id, "status": handoff.status},
            }

        if request.tool == "book_appointment":
            service_id = parameters.get("service_id")
            doctor_id = parameters.get("doctor_id")
=======
        if request.tool == "book_appointment":
            service_id = parameters.get("service_id")
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            slot_id = parameters.get("time_slot_id")
            if not service_id:
                raise BackendError(
                    422,
                    "SERVICE_CONTEXT_REQUIRED",
                    "Please provide the service before booking; the agent does not choose one automatically",
                )
            if not slot_id and parameters.get("date") and parameters.get("time"):
<<<<<<< HEAD
                tz_offset = parameters.get("timezone_offset")
                if not tz_offset:
                    profile = get_clinic_profile(session)
                    if profile and profile.timezone_offset:
                        tz_offset = profile.timezone_offset
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                slot_id = _slot_id_from_date_time(
                    session,
                    str(service_id),
                    str(parameters["date"]),
                    str(parameters["time"]),
<<<<<<< HEAD
                    tz_offset,
                    str(doctor_id) if doctor_id else None,
=======
                    parameters.get("timezone_offset"),
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                )
            if not slot_id:
                raise BackendError(
                    422,
                    "TIME_SLOT_CONTEXT_REQUIRED",
                    "Please select an available time slot before booking",
                )
            payload = AppointmentCreate.model_validate(
                {
                    "service_id": service_id,
<<<<<<< HEAD
                    "doctor_id": doctor_id,
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                    "time_slot_id": slot_id,
                    "user_id": parameters.get("user_id") or context.get("user_id"),
                    "patient_name": parameters.get("patient_name"),
                    "notes": parameters.get("notes"),
                }
            )
            appointment, _ = create_appointment(session, payload, request.idempotency_key)
            session.flush()
<<<<<<< HEAD
            return _appointment_success(appointment, "Appointment booked successfully")

        if request.tool == "check_availability":
            if (
                not parameters.get("service_id")
                and not parameters.get("doctor_id")
                and (parameters.get("specialization") or parameters.get("doctor_query"))
            ):
                matching_docs = list_doctors(
                    session,
                    specialization=parameters.get("specialization"),
                    query=parameters.get("doctor_query"),
                )
                if matching_docs:
                    parameters["doctor_id"] = matching_docs[0].id
                    if matching_docs[0].services:
                        parameters["service_id"] = matching_docs[0].services[0].id

            if (
                (parameters.get("earliest") or parameters.get("after_time") or parameters.get("time_window"))
                and not parameters.get("date")
                and not parameters.get("start_at")
            ):
                now = datetime.now(timezone.utc)
                parameters["start_at"] = now.isoformat()
                parameters["end_at"] = (now + timedelta(days=14)).isoformat()

            if not parameters.get("timezone_offset") and not parameters.get("start_at"):
                profile = get_clinic_profile(session)
                if profile and profile.timezone_offset:
                    parameters["timezone_offset"] = profile.timezone_offset

            query = self._availability_query(parameters)
            slots = find_available_slots(session, query)

            after_time = parameters.get("after_time")
            time_window = parameters.get("time_window")
            filtered: list[tuple[TimeSlot, Any]] = []
            for slot, service in slots:
                slot_hour = slot.starts_at.hour
                slot_hhmm = slot.starts_at.strftime("%H:%M")
                if after_time and slot_hhmm < str(after_time):
                    continue
                if time_window == "morning" and not (6 <= slot_hour < 12):
                    continue
                if time_window == "afternoon" and not (12 <= slot_hour < 17):
                    continue
                if time_window == "evening" and not (16 <= slot_hour <= 22):
                    continue
                filtered.append((slot, service))

=======
            return {
                "success": True,
                "message": "Appointment booked successfully",
                "data": {"appointment_id": appointment.id, "status": appointment.status},
            }

        if request.tool == "check_availability":
            query = self._availability_query(parameters)
            slots = find_available_slots(session, query)
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            return {
                "success": True,
                "message": "Availability checked",
                "data": {
                    "slots": [
                        {
                            "time_slot_id": slot.id,
                            "service_id": service.id,
                            "service_name": service.name,
<<<<<<< HEAD
                            "doctor_id": slot.doctor_id,
                            "doctor_name": slot.doctor.full_name if slot.doctor else None,
                            "starts_at": slot.starts_at.isoformat(),
                            "ends_at": slot.ends_at.isoformat(),
                        }
                        for slot, service in filtered
=======
                            "starts_at": slot.starts_at.isoformat(),
                            "ends_at": slot.ends_at.isoformat(),
                        }
                        for slot, service in slots
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                    ]
                },
            }

        if request.tool == "cancel_appointment":
            appointment_id = parameters.get("appointment_id")
            if not appointment_id:
                raise BackendError(422, "APPOINTMENT_ID_REQUIRED", "An appointment ID is required")
<<<<<<< HEAD
            existing = get_appointment(session, str(appointment_id))
            ctx_user_id = context.get("user_id")
            if ctx_user_id and existing.user_id != str(ctx_user_id):
                raise BackendError(403, "FORBIDDEN", "You can only cancel your own appointments")
            appointment, _ = cancel_appointment(session, str(appointment_id))
            return _appointment_success(appointment, "Appointment cancelled")
=======
            appointment, _ = cancel_appointment(session, str(appointment_id))
            return {
                "success": True,
                "message": "Appointment cancelled",
                "data": {"appointment_id": appointment.id, "status": appointment.status},
            }
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

        if request.tool == "reschedule_appointment":
            appointment_id = parameters.get("appointment_id")
            time_slot_id = parameters.get("time_slot_id")
<<<<<<< HEAD
            if not appointment_id:
                raise BackendError(422, "APPOINTMENT_ID_REQUIRED", "An appointment ID is required")
            existing = get_appointment(session, str(appointment_id))
            ctx_user_id = context.get("user_id")
            if ctx_user_id and existing.user_id != str(ctx_user_id):
                raise BackendError(403, "FORBIDDEN", "You can only reschedule your own appointments")
            if not time_slot_id and parameters.get("date") and parameters.get("time"):
                tz_offset = parameters.get("timezone_offset")
                if not tz_offset:
                    profile = get_clinic_profile(session)
                    if profile and profile.timezone_offset:
                        tz_offset = profile.timezone_offset
                time_slot_id = _slot_id_from_date_time(
                    session,
                    existing.service_id,
                    str(parameters["date"]),
                    str(parameters["time"]),
                    tz_offset,
                    existing.doctor_id,
                )
            if not time_slot_id:
=======
            if not appointment_id or not time_slot_id:
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                raise BackendError(
                    422,
                    "RESCHEDULE_CONTEXT_REQUIRED",
                    "Appointment ID and an explicitly selected replacement time slot are required",
                )
            appointment, _ = reschedule_appointment(session, str(appointment_id), str(time_slot_id))
<<<<<<< HEAD
            return _appointment_success(appointment, "Appointment rescheduled")
=======
            return {
                "success": True,
                "message": "Appointment rescheduled",
                "data": {"appointment_id": appointment.id, "status": appointment.status},
            }
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

        raise BackendError(400, "UNKNOWN_TOOL", "The requested tool is not supported")

    @staticmethod
    def _availability_query(parameters: dict[str, Any]) -> AvailabilityQuery:
        start_text = parameters.get("start_at")
        end_text = parameters.get("end_at")
        if start_text and end_text:
            start_at = datetime.fromisoformat(str(start_text).replace("Z", "+00:00"))
            end_at = datetime.fromisoformat(str(end_text).replace("Z", "+00:00"))
        else:
            date_text = str(parameters.get("date", ""))
            if not _DATE_ONLY.fullmatch(date_text):
                raise BackendError(
                    422,
                    "EXPLICIT_DATE_REQUIRED",
                    "Availability requires an ISO calendar date or explicit start_at/end_at",
                )
            date_value = date.fromisoformat(date_text)
            timezone_offset = parameters.get("timezone_offset")
<<<<<<< HEAD
            offset = _timezone_from_offset(timezone_offset)
=======
            offset = timezone.utc
            if timezone_offset:
                offset_value = datetime.fromisoformat(f"2000-01-01T00:00:00{timezone_offset}")
                if offset_value.tzinfo is None:
                    raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must include an offset")
                offset = offset_value.tzinfo
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            start_at = datetime.combine(date_value, time_type.min, tzinfo=offset)
            end_at = start_at + timedelta(days=1)

        return AvailabilityQuery.model_validate(
            {
                "start_at": start_at,
                "end_at": end_at,
                "service_id": parameters.get("service_id"),
<<<<<<< HEAD
                "doctor_id": parameters.get("doctor_id"),
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                "limit": 100,
            }
        )


class AgentService:
<<<<<<< HEAD
    """Calls the CarePlusAgent and supplies a request-scoped DB tool and KB context."""
=======
    """Calls the existing agent and supplies a request-scoped backend tool context."""
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

    def __init__(
        self,
        agent: CarePlusAgent | None = None,
        tool_client: DatabaseToolClient | None = None,
    ) -> None:
        self.tool_client = tool_client or DatabaseToolClient()
        self.agent = agent or CarePlusAgent(self.tool_client)

    def process_turn(self, request: ConversationRequest):
        context = {
            "session_id": request.session_id,
            "user_id": request.user_id,
            "metadata": dict(request.metadata),
        }
<<<<<<< HEAD
        self._sync_knowledge_base()
        self._restore_recent_history(request.session_id)
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        token = _AGENT_CONTEXT.set(context)
        try:
            response = self.agent.process(request)
            self._persist_turn(request, response.message)
            return response
        finally:
            _AGENT_CONTEXT.reset(token)

<<<<<<< HEAD
    def _sync_knowledge_base(self) -> None:
        try:
            with session_scope(self.tool_client.session_factory) as session:
                kb = build_clinic_knowledge_base(session)
                if kb is not None:
                    self.agent.knowledge_base = kb
        except SQLAlchemyError:
            pass

    def _restore_recent_history(self, session_id: str) -> None:
        state = self.agent.store.get(session_id)
        if state.history:
            return
        try:
            with session_scope(self.tool_client.session_factory) as session:
                turns = session.scalars(
                    select(Conversation)
                    .where(Conversation.session_id == session_id)
                    .order_by(Conversation.created_at.desc())
                    .limit(10)
                ).all()
                for turn in reversed(turns):
                    state.add_turn(turn.role, turn.content)
        except SQLAlchemyError:
            pass

=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    def _persist_turn(self, request: ConversationRequest, assistant_message: str) -> None:
        user_id: str | None = None
        if request.user_id:
            try:
                candidate_id = str(UUID(request.user_id))
            except ValueError:
                candidate_id = ""
            if candidate_id:
                try:
                    with session_scope(self.tool_client.session_factory) as session:
                        if session.get(User, candidate_id) is not None:
                            user_id = candidate_id
                        session.add_all(
                            [
                                Conversation(
                                    session_id=request.session_id,
                                    user_id=user_id,
                                    role="user",
                                    content=request.message,
                                ),
                                Conversation(
                                    session_id=request.session_id,
                                    user_id=user_id,
                                    role="assistant",
                                    content=assistant_message,
                                ),
                            ]
                        )
                except SQLAlchemyError as exc:
                    logger.warning("Agent conversation persistence failed (%s)", type(exc).__name__)
                return

        try:
            with session_scope(self.tool_client.session_factory) as session:
                session.add_all(
                    [
                        Conversation(
                            session_id=request.session_id,
                            user_id=None,
                            role="user",
                            content=request.message,
                        ),
                        Conversation(
                            session_id=request.session_id,
                            user_id=None,
                            role="assistant",
                            content=assistant_message,
                        ),
                    ]
                )
        except SQLAlchemyError as exc:
            logger.warning("Agent conversation persistence failed (%s)", type(exc).__name__)

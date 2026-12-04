"""Adapters between the existing agent protocol and database-backed services."""

from __future__ import annotations

import logging
import re
import time
from contextvars import ContextVar
from datetime import date, datetime, time as time_type, timedelta, timezone
from typing import Any, Mapping
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from ai_agent import CarePlusAgent
from ai_agent.models import ConversationRequest, ToolRequest
from database import SessionLocal, session_scope
from database.models import Conversation, Service, TimeSlot, ToolExecutionLog, User

from ..errors import BackendError
from ..schemas import AppointmentCreate, AvailabilityQuery
from .availability import find_available_slots
from .booking import cancel_appointment, create_appointment, reschedule_appointment

logger = logging.getLogger(__name__)

_AGENT_CONTEXT: ContextVar[dict[str, Any] | None] = ContextVar("care_plus_agent_context", default=None)
_AGENT_METADATA_KEYS = {
    "service_id",
    "time_slot_id",
    "user_id",
    "start_at",
    "end_at",
    "timezone_offset",
}
_DATE_ONLY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _failure(message: str, error_code: str) -> dict[str, Any]:
    return {"success": False, "message": message, "error_code": error_code}


def _slot_id_from_date_time(
    session: Session,
    service_id: str,
    date_text: str,
    time_text: str,
    timezone_offset: str | None,
) -> str:
    offset = timezone.utc
    if timezone_offset:
        try:
            offset_value = datetime.fromisoformat(f"2000-01-01T00:00:00{timezone_offset}")
        except ValueError as exc:
            raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must be an ISO 8601 offset") from exc
        if offset_value.tzinfo is None:
            raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must include an offset")
        offset = offset_value.tzinfo

    normalized_date = date_text.strip().lower()
    if normalized_date == "today":
        date_value = datetime.now(offset).date()
    elif normalized_date == "tomorrow":
        date_value = datetime.now(offset).date() + timedelta(days=1)
    elif _DATE_ONLY.fullmatch(date_text):
        date_value = date.fromisoformat(date_text)
    else:
        raise BackendError(
            422,
            "EXPLICIT_DATE_REQUIRED",
            "Please provide a calendar date and explicit service/time-slot context",
        )
    parsed_time: time_type | None = None
    for pattern in ("%H:%M", "%I %p", "%I:%M %p"):
        try:
            parsed_time = datetime.strptime(time_text.strip().upper(), pattern).time()
            break
        except ValueError:
            continue
    if parsed_time is None:
        raise BackendError(422, "INVALID_TIME", "The requested appointment time is invalid")

    requested_start = datetime.combine(date_value, parsed_time, tzinfo=offset).astimezone(timezone.utc)
    slot = session.scalar(
        select(TimeSlot).where(
            TimeSlot.service_id == service_id,
            TimeSlot.starts_at == requested_start,
        )
    )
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
        if request.tool == "book_appointment":
            service_id = parameters.get("service_id")
            if not service_id and parameters.get("service_name"):
                requested_service = str(parameters["service_name"]).strip()
                matched = session.scalar(
                    select(Service).where(
                        Service.is_active.is_(True),
                        func.lower(Service.name) == requested_service.lower(),
                    )
                )
                if matched is None:
                    active_services = list(
                        session.scalars(
                            select(Service).where(Service.is_active.is_(True)).order_by(Service.name)
                        )
                    )
                    partial = [
                        svc for svc in active_services
                        if requested_service.lower() in svc.name.lower()
                    ]
                    if len(partial) == 1:
                        matched = partial[0]
                    else:
                        available = ", ".join(svc.name for svc in active_services)
                        hint = f" Available services: {available}." if available else ""
                        raise BackendError(
                            404,
                            "SERVICE_NOT_FOUND",
                            f"I could not find an active service named '{requested_service}'.{hint}",
                        )
                service_id = matched.id
            slot_id = parameters.get("time_slot_id")
            if not service_id:
                raise BackendError(
                    422,
                    "SERVICE_CONTEXT_REQUIRED",
                    "Please provide the service before booking; the agent does not choose one automatically",
                )
            if not slot_id and parameters.get("date") and parameters.get("time"):
                slot_id = _slot_id_from_date_time(
                    session,
                    str(service_id),
                    str(parameters["date"]),
                    str(parameters["time"]),
                    parameters.get("timezone_offset"),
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
                    "time_slot_id": slot_id,
                    "user_id": parameters.get("user_id") or context.get("user_id"),
                    "patient_name": parameters.get("patient_name"),
                    "notes": parameters.get("notes"),
                }
            )
            appointment, _ = create_appointment(session, payload, request.idempotency_key)
            session.flush()
            return {
                "success": True,
                "message": "Appointment booked successfully",
                "data": {"appointment_id": appointment.id, "status": appointment.status},
            }

        if request.tool == "check_availability":
            query = self._availability_query(parameters)
            slots = find_available_slots(session, query)
            return {
                "success": True,
                "message": "Availability checked",
                "data": {
                    "slots": [
                        {
                            "time_slot_id": slot.id,
                            "service_id": service.id,
                            "service_name": service.name,
                            "starts_at": slot.starts_at.isoformat(),
                            "ends_at": slot.ends_at.isoformat(),
                        }
                        for slot, service in slots
                    ]
                },
            }

        if request.tool == "cancel_appointment":
            appointment_id = parameters.get("appointment_id")
            if not appointment_id:
                raise BackendError(422, "APPOINTMENT_ID_REQUIRED", "An appointment ID is required")
            appointment, _ = cancel_appointment(session, str(appointment_id))
            return {
                "success": True,
                "message": "Appointment cancelled",
                "data": {"appointment_id": appointment.id, "status": appointment.status},
            }

        if request.tool == "reschedule_appointment":
            appointment_id = parameters.get("appointment_id")
            time_slot_id = parameters.get("time_slot_id")
            if not appointment_id or not time_slot_id:
                raise BackendError(
                    422,
                    "RESCHEDULE_CONTEXT_REQUIRED",
                    "Appointment ID and an explicitly selected replacement time slot are required",
                )
            appointment, _ = reschedule_appointment(session, str(appointment_id), str(time_slot_id))
            return {
                "success": True,
                "message": "Appointment rescheduled",
                "data": {"appointment_id": appointment.id, "status": appointment.status},
            }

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
            offset = timezone.utc
            if timezone_offset:
                offset_value = datetime.fromisoformat(f"2000-01-01T00:00:00{timezone_offset}")
                if offset_value.tzinfo is None:
                    raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must include an offset")
                offset = offset_value.tzinfo
            start_at = datetime.combine(date_value, time_type.min, tzinfo=offset)
            end_at = start_at + timedelta(days=1)

        return AvailabilityQuery.model_validate(
            {
                "start_at": start_at,
                "end_at": end_at,
                "service_id": parameters.get("service_id"),
                "limit": 100,
            }
        )


class AgentService:
    """Calls the existing agent and supplies a request-scoped backend tool context."""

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
        token = _AGENT_CONTEXT.set(context)
        try:
            response = self.agent.process(request)
            self._persist_turn(request, response.message)
            return response
        finally:
            _AGENT_CONTEXT.reset(token)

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

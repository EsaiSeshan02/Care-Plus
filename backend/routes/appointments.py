"""Appointment creation and lifecycle endpoints."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Response, status
from sqlalchemy.orm import Session

from ..dependencies import get_database_session
from ..errors import BackendError
from ..schemas import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentReschedule,
    Envelope,
)
from ..services.booking import (
    cancel_appointment,
    create_appointment,
    get_appointment,
    reschedule_appointment,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/appointments", tags=["appointments"])


def _validate_idempotency_key(value: str | None) -> str | None:
    if value is None:
        return None
    key = value.strip()
    if not key or len(key) > 128:
        raise BackendError(422, "INVALID_IDEMPOTENCY_KEY", "Idempotency-Key must contain 1 to 128 characters")
    return key


@router.post("", response_model=Envelope[AppointmentRead], status_code=status.HTTP_201_CREATED)
def create(
    payload: AppointmentCreate,
    response: Response,
    session: Session = Depends(get_database_session),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    key = _validate_idempotency_key(idempotency_key)
    with session.begin():
        appointment, created = create_appointment(session, payload, key)
        result = AppointmentRead.model_validate(appointment)
    response.status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
    message = "Appointment booked successfully" if created else "Existing booking returned"
    logger.info("Appointment creation completed (created=%s)", created)
    return {"success": True, "message": message, "data": result}


@router.get("/{appointment_id}", response_model=Envelope[AppointmentRead])
def retrieve(
    appointment_id: UUID,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    appointment = get_appointment(session, appointment_id)
    return {
        "success": True,
        "message": "Appointment retrieved",
        "data": AppointmentRead.model_validate(appointment),
    }


@router.post("/{appointment_id}/cancel", response_model=Envelope[AppointmentRead])
def cancel(
    appointment_id: UUID,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        appointment, changed = cancel_appointment(session, appointment_id)
        result = AppointmentRead.model_validate(appointment)
    logger.info("Appointment cancellation completed (changed=%s)", changed)
    return {
        "success": True,
        "message": "Appointment cancelled" if changed else "Appointment was already cancelled",
        "data": result,
    }


@router.put("/{appointment_id}/reschedule", response_model=Envelope[AppointmentRead])
def reschedule(
    appointment_id: UUID,
    payload: AppointmentReschedule,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        appointment, changed = reschedule_appointment(
            session,
            appointment_id,
            payload.time_slot_id,
        )
        result = AppointmentRead.model_validate(appointment)
    logger.info("Appointment rescheduling completed (changed=%s)", changed)
    return {
        "success": True,
        "message": "Appointment rescheduled" if changed else "Appointment already uses this time slot",
        "data": result,
    }

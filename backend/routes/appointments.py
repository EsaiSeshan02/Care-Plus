"""Appointment creation, listing, and lifecycle endpoints with record-level ownership."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from database.models import Appointment, User

from ..dependencies import get_database_session, get_optional_current_user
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


def _assert_appointment_access(appointment: Appointment, current_user: User | None) -> None:
    if current_user is None or current_user.role in {"staff", "admin"}:
        return
    if appointment.user_id != current_user.id:
        raise BackendError(403, "FORBIDDEN", "You do not have permission to access this appointment")


@router.get("", response_model=Envelope[list[AppointmentRead]])
def list_appointments(
    user_id: UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    current_user: User | None = Depends(get_optional_current_user),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    stmt = (
        select(Appointment)
        .options(
            joinedload(Appointment.time_slot),
            joinedload(Appointment.service),
            joinedload(Appointment.doctor),
        )
        .order_by(Appointment.created_at.desc())
    )
    if current_user is not None:
        if current_user.role in {"staff", "admin"}:
            if user_id:
                stmt = stmt.where(Appointment.user_id == str(user_id))
        else:
            if user_id and str(user_id) != current_user.id:
                raise BackendError(403, "FORBIDDEN", "Cannot list appointments belonging to another patient")
            stmt = stmt.where(Appointment.user_id == current_user.id)
    else:
        if user_id is None:
            return {"success": True, "message": "Appointments retrieved", "data": []}
        stmt = stmt.where(Appointment.user_id == str(user_id))

    if status_filter:
        stmt = stmt.where(Appointment.status == status_filter)

    rows = list(session.scalars(stmt).all())
    return {
        "success": True,
        "message": "Appointments retrieved",
        "data": [AppointmentRead.model_validate(item) for item in rows],
    }


@router.post("", response_model=Envelope[AppointmentRead], status_code=status.HTTP_201_CREATED)
def create(
    payload: AppointmentCreate,
    response: Response,
    current_user: User | None = Depends(get_optional_current_user),
    session: Session = Depends(get_database_session),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    key = _validate_idempotency_key(idempotency_key)
    effective_payload = payload
    if current_user is not None and current_user.role == "patient":
        if payload.user_id is not None and str(payload.user_id) != current_user.id:
            raise BackendError(403, "FORBIDDEN", "Cannot create an appointment for another patient account")
        effective_payload = payload.model_copy(
            update={
                "user_id": UUID(current_user.id),
                "patient_name": payload.patient_name or current_user.full_name,
            }
        )

    with session.begin():
        appointment, created = create_appointment(session, effective_payload, key)
        result = AppointmentRead.model_validate(appointment)
    response.status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
    message = "Appointment booked successfully" if created else "Existing booking returned"
    logger.info("Appointment creation completed (created=%s)", created)
    return {"success": True, "message": message, "data": result}


@router.get("/{appointment_id}", response_model=Envelope[AppointmentRead])
def retrieve(
    appointment_id: UUID,
    current_user: User | None = Depends(get_optional_current_user),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    appointment = get_appointment(session, appointment_id)
    _assert_appointment_access(appointment, current_user)
    return {
        "success": True,
        "message": "Appointment retrieved",
        "data": AppointmentRead.model_validate(appointment),
    }


@router.post("/{appointment_id}/cancel", response_model=Envelope[AppointmentRead])
def cancel(
    appointment_id: UUID,
    current_user: User | None = Depends(get_optional_current_user),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        existing = get_appointment(session, appointment_id)
        _assert_appointment_access(existing, current_user)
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
    current_user: User | None = Depends(get_optional_current_user),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        existing = get_appointment(session, appointment_id)
        _assert_appointment_access(existing, current_user)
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

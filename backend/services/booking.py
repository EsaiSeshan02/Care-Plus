"""Transactional appointment booking, cancellation, and rescheduling."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import case, select, update
from sqlalchemy.orm import Session

from database.models import Appointment, Service, TimeSlot, User

from ..errors import BackendError
<<<<<<< HEAD
from .reminders import (
    cancel_reminders_for_appointment,
    reschedule_reminders_for_appointment,
    schedule_reminders_for_appointment,
)
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
from ..schemas import AppointmentCreate


def _reserve_slot(session: Session, service: Service, slot: TimeSlot) -> None:
    """Atomically claim one unit of slot capacity."""

    now = datetime.now(timezone.utc)
    result = session.execute(
        update(TimeSlot)
        .where(
            TimeSlot.id == slot.id,
            TimeSlot.service_id == service.id,
            TimeSlot.is_available.is_(True),
            TimeSlot.booked_count < TimeSlot.capacity,
            TimeSlot.starts_at > now,
        )
        .values(
            booked_count=TimeSlot.booked_count + 1,
            is_available=case(
                (TimeSlot.booked_count + 1 < TimeSlot.capacity, True),
                else_=False,
            ),
        )
        .execution_options(synchronize_session=False)
    )
    if result.rowcount != 1:
        raise BackendError(409, "SLOT_UNAVAILABLE", "The requested time slot is unavailable")
    session.refresh(slot)


def _release_slot(session: Session, slot: TimeSlot, service: Service) -> None:
    """Return a previously reserved capacity unit to a future active slot."""

    slot_start = slot.starts_at
    if slot_start.tzinfo is None or slot_start.utcoffset() is None:
        slot_start = slot_start.replace(tzinfo=timezone.utc)
    future_and_active = slot_start > datetime.now(timezone.utc) and service.is_active
    result = session.execute(
        update(TimeSlot)
        .where(TimeSlot.id == slot.id, TimeSlot.booked_count > 0)
        .values(
            booked_count=TimeSlot.booked_count - 1,
            is_available=future_and_active,
        )
        .execution_options(synchronize_session=False)
    )
    if result.rowcount != 1:
        raise BackendError(409, "SLOT_STATE_CONFLICT", "The slot reservation could not be released")
    session.refresh(slot)


def _matching_idempotent_appointment(
    session: Session,
    key: str | None,
    payload: AppointmentCreate,
    patient_name: str | None = None,
) -> Appointment | None:
    if not key:
        return None
    existing = session.scalar(select(Appointment).where(Appointment.idempotency_key == key))
    if existing is None:
        return None
    requested_patient = patient_name or payload.patient_name
    same_request = (
        existing.service_id == str(payload.service_id)
        and existing.time_slot_id == str(payload.time_slot_id)
        and existing.user_id == (str(payload.user_id) if payload.user_id else None)
        and (requested_patient is None or existing.patient_name == requested_patient)
        and existing.notes == payload.notes
    )
    if not same_request:
        raise BackendError(
            409,
            "IDEMPOTENCY_KEY_REUSED",
            "This idempotency key was already used for a different booking",
        )
    return existing


def create_appointment(
    session: Session,
    payload: AppointmentCreate,
    idempotency_key: str | None = None,
) -> tuple[Appointment, bool]:
    """Create one confirmed appointment; caller must wrap this in a transaction."""

    patient_name = payload.patient_name
    existing = _matching_idempotent_appointment(session, idempotency_key, payload, patient_name)
    if existing is not None:
        return existing, False

    service = session.get(Service, str(payload.service_id))
    if service is None or not service.is_active:
        raise BackendError(404, "SERVICE_NOT_FOUND", "The requested service was not found")

    user: User | None = None
    if payload.user_id:
        user = session.get(User, str(payload.user_id))
        if user is None or not user.is_active:
            raise BackendError(404, "USER_NOT_FOUND", "The requested customer was not found")
        patient_name = patient_name or user.full_name

    if not patient_name:
        raise BackendError(422, "PATIENT_NAME_REQUIRED", "A patient name or valid user_id is required")

    slot = session.get(TimeSlot, str(payload.time_slot_id))
    if slot is None:
        raise BackendError(404, "TIME_SLOT_NOT_FOUND", "The requested time slot was not found")
    if slot.service_id != service.id:
        raise BackendError(
            422,
            "SERVICE_SLOT_MISMATCH",
            "The selected time slot does not belong to the requested service",
        )
<<<<<<< HEAD
    resolved_doctor_id = str(payload.doctor_id) if payload.doctor_id else slot.doctor_id
    if payload.doctor_id and slot.doctor_id and str(payload.doctor_id) != slot.doctor_id:
        raise BackendError(
            422,
            "DOCTOR_SLOT_MISMATCH",
            "The selected time slot does not belong to the requested doctor",
        )
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

    _reserve_slot(session, service, slot)
    appointment = Appointment(
        user=user,
        service=service,
<<<<<<< HEAD
        doctor_id=resolved_doctor_id,
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        time_slot=slot,
        patient_name=patient_name,
        notes=payload.notes,
        status="confirmed",
        idempotency_key=idempotency_key,
    )
    session.add(appointment)
    session.flush()
<<<<<<< HEAD
    schedule_reminders_for_appointment(session, appointment)
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    return appointment, True


def get_appointment(session: Session, appointment_id: UUID | str) -> Appointment:
    appointment = session.scalar(
        select(Appointment)
        .where(Appointment.id == str(appointment_id))
    )
    if appointment is None:
        raise BackendError(404, "APPOINTMENT_NOT_FOUND", "The requested appointment was not found")
    return appointment


def cancel_appointment(
    session: Session,
    appointment_id: UUID | str,
) -> tuple[Appointment, bool]:
    """Cancel an active appointment and release its slot in the same transaction."""

    appointment = session.scalar(
        select(Appointment)
        .where(Appointment.id == str(appointment_id))
        .with_for_update()
    )
    if appointment is None:
        raise BackendError(404, "APPOINTMENT_NOT_FOUND", "The requested appointment was not found")
    if appointment.status == "cancelled":
        return appointment, False
    if appointment.status == "completed":
        raise BackendError(409, "APPOINTMENT_COMPLETED", "A completed appointment cannot be cancelled")

    service = session.get(Service, appointment.service_id)
    slot = session.get(TimeSlot, appointment.time_slot_id)
    if service is None or slot is None:
        raise BackendError(409, "APPOINTMENT_DATA_INVALID", "Appointment scheduling data is unavailable")

    _release_slot(session, slot, service)
    appointment.status = "cancelled"
<<<<<<< HEAD
    cancel_reminders_for_appointment(session, appointment.id)
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    session.flush()
    return appointment, True


def reschedule_appointment(
    session: Session,
    appointment_id: UUID | str,
    time_slot_id: UUID | str,
) -> tuple[Appointment, bool]:
    """Move an active appointment to a free slot for the same service."""

    appointment = session.scalar(
        select(Appointment)
        .where(Appointment.id == str(appointment_id))
        .with_for_update()
    )
    if appointment is None:
        raise BackendError(404, "APPOINTMENT_NOT_FOUND", "The requested appointment was not found")
    if appointment.status == "cancelled":
        raise BackendError(409, "APPOINTMENT_CANCELLED", "A cancelled appointment cannot be rescheduled")
    if appointment.status == "completed":
        raise BackendError(409, "APPOINTMENT_COMPLETED", "A completed appointment cannot be rescheduled")
    if appointment.time_slot_id == str(time_slot_id):
        return appointment, False

    service = session.get(Service, appointment.service_id)
    old_slot = session.get(TimeSlot, appointment.time_slot_id)
    new_slot = session.get(TimeSlot, str(time_slot_id))
    if service is None or old_slot is None:
        raise BackendError(409, "APPOINTMENT_DATA_INVALID", "Appointment scheduling data is unavailable")
    if new_slot is None:
        raise BackendError(404, "TIME_SLOT_NOT_FOUND", "The requested time slot was not found")
    if new_slot.service_id != service.id:
        raise BackendError(
            422,
            "SERVICE_SLOT_MISMATCH",
            "The selected time slot does not belong to the appointment service",
        )

    _reserve_slot(session, service, new_slot)
    _release_slot(session, old_slot, service)
    appointment.time_slot = new_slot
<<<<<<< HEAD
    appointment.doctor_id = new_slot.doctor_id or appointment.doctor_id
    reschedule_reminders_for_appointment(session, appointment)
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    session.flush()
    return appointment, True

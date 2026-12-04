"""Appointment availability queries."""

from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

<<<<<<< HEAD
from database.models import Doctor, Service, TimeSlot
=======
from database.models import Service, TimeSlot
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

from ..errors import BackendError
from ..schemas import AvailabilityQuery


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise BackendError(422, "INVALID_DATETIME", "Date/time values must include a timezone offset")
    return value.astimezone(timezone.utc)


def find_available_slots(
    session: Session,
    query: AvailabilityQuery,
) -> list[tuple[TimeSlot, Service]]:
    """Return real, capacity-available slots in the requested time range."""

    start_at = _as_utc(query.start_at)
    end_at = _as_utc(query.end_at)
    service_id = str(query.service_id) if query.service_id else None
<<<<<<< HEAD
    doctor_id = str(query.doctor_id) if query.doctor_id else None
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

    if service_id:
        service = session.get(Service, service_id)
        if service is None or not service.is_active:
            raise BackendError(404, "SERVICE_NOT_FOUND", "The requested service was not found")

<<<<<<< HEAD
    if doctor_id:
        doctor = session.get(Doctor, doctor_id)
        if doctor is None or not doctor.is_active:
            raise BackendError(404, "DOCTOR_NOT_FOUND", "The requested doctor was not found")

    statement = (
        select(TimeSlot, Service)
        .join(Service, TimeSlot.service_id == Service.id)
        .outerjoin(Doctor, TimeSlot.doctor_id == Doctor.id)
=======
    statement = (
        select(TimeSlot, Service)
        .join(Service, TimeSlot.service_id == Service.id)
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        .where(
            Service.is_active.is_(True),
            TimeSlot.is_available.is_(True),
            TimeSlot.booked_count < TimeSlot.capacity,
            TimeSlot.starts_at >= start_at,
            TimeSlot.starts_at < end_at,
            TimeSlot.starts_at > datetime.now(timezone.utc),
        )
        .order_by(TimeSlot.starts_at, Service.name)
        .limit(query.limit)
    )
    if service_id:
        statement = statement.where(TimeSlot.service_id == service_id)
<<<<<<< HEAD
    if doctor_id:
        statement = statement.where(TimeSlot.doctor_id == doctor_id)
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    return list(session.execute(statement).all())

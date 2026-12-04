"""Appointment availability endpoint."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..dependencies import get_database_session
from ..schemas import AvailabilityQuery, AvailabilityRead, Envelope
from ..services.availability import find_available_slots

router = APIRouter(prefix="/availability", tags=["availability"])


@router.get("", response_model=Envelope[list[AvailabilityRead]])
def check(
    query: AvailabilityQuery = Query(),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    slots = find_available_slots(session, query)
    data = [
        AvailabilityRead(
            time_slot_id=slot.id,
            service_id=service.id,
            service_name=service.name,
<<<<<<< HEAD
            doctor_id=slot.doctor_id,
            doctor_name=slot.doctor.full_name if slot.doctor else None,
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            starts_at=slot.starts_at,
            ends_at=slot.ends_at,
            capacity=slot.capacity,
            remaining_capacity=slot.capacity - slot.booked_count,
        )
        for slot, service in slots
    ]
    return {
        "success": True,
        "message": "Availability checked",
        "data": data,
    }

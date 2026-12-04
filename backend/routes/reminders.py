"""Reminder listing and dispatch endpoints."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import AppointmentReminder, User

from ..dependencies import (
    get_database_session,
    get_optional_current_user,
    require_staff_or_admin,
)
from ..errors import BackendError
from ..schemas import Envelope, ReminderRead
from ..services.reminders import process_due_reminders

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.get("", response_model=Envelope[list[ReminderRead]])
def list_reminders(
    appointment_id: UUID | None = Query(default=None),
    user_id: UUID | None = Query(default=None),
    current_user: User | None = Depends(get_optional_current_user),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    stmt = select(AppointmentReminder).order_by(AppointmentReminder.remind_at.asc())
    if current_user is not None:
        if current_user.role in {"staff", "admin"}:
            if user_id:
                stmt = stmt.where(AppointmentReminder.user_id == str(user_id))
        else:
            if user_id and str(user_id) != current_user.id:
                raise BackendError(403, "FORBIDDEN", "Cannot view reminders belonging to another patient")
            stmt = stmt.where(AppointmentReminder.user_id == current_user.id)
    elif appointment_id is None and user_id is None:
        return {"success": True, "message": "Reminders retrieved", "data": []}
    elif user_id is not None:
        stmt = stmt.where(AppointmentReminder.user_id == str(user_id))

    if appointment_id is not None:
        stmt = stmt.where(AppointmentReminder.appointment_id == str(appointment_id))

    rows = list(session.scalars(stmt).all())
    return {
        "success": True,
        "message": "Reminders retrieved",
        "data": [ReminderRead.model_validate(r) for r in rows],
    }


@router.post("/process", response_model=Envelope[dict[str, int]])
def trigger_due_reminders(
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        counts = process_due_reminders(session)
    return {
        "success": True,
        "message": "Due appointment reminders processed",
        "data": counts,
    }

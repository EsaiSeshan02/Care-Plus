<<<<<<< HEAD
"""Customer creation, retrieval, and reminder preferences with record-level access control."""
=======
"""Customer creation and retrieval endpoints."""
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import User

<<<<<<< HEAD
from ..dependencies import get_database_session, get_optional_current_user
from ..errors import BackendError
from ..schemas import Envelope, ReminderPreferencesUpdate, UserCreate, UserRead
=======
from ..dependencies import get_database_session
from ..errors import BackendError
from ..schemas import Envelope, UserCreate, UserRead
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

router = APIRouter(prefix="/users", tags=["users"])


<<<<<<< HEAD
def _assert_user_access(user_id: UUID, current_user: User | None) -> None:
    if current_user is None or current_user.role in {"staff", "admin"}:
        return
    if str(user_id) != current_user.id:
        raise BackendError(403, "FORBIDDEN", "You do not have permission to access this user profile")


=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
@router.post("", response_model=Envelope[UserRead], status_code=status.HTTP_201_CREATED)
def create(
    payload: UserCreate,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        if payload.email is not None:
<<<<<<< HEAD
            existing = session.scalar(select(User).where(User.email == str(payload.email).lower()))
=======
            existing = session.scalar(select(User).where(User.email == str(payload.email)))
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            if existing is not None:
                raise BackendError(409, "USER_ALREADY_EXISTS", "A customer with that email already exists")
        user = User(
            full_name=payload.full_name,
<<<<<<< HEAD
            email=str(payload.email).lower() if payload.email is not None else None,
=======
            email=str(payload.email) if payload.email is not None else None,
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            phone=payload.phone,
        )
        session.add(user)
        session.flush()
        result = UserRead.model_validate(user)
    return {"success": True, "message": "Customer created", "data": result}


@router.get("/{user_id}", response_model=Envelope[UserRead])
def retrieve(
    user_id: UUID,
<<<<<<< HEAD
    current_user: User | None = Depends(get_optional_current_user),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    _assert_user_access(user_id, current_user)
=======
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    user = session.get(User, str(user_id))
    if user is None:
        raise BackendError(404, "USER_NOT_FOUND", "The requested customer was not found")
    return {"success": True, "message": "Customer retrieved", "data": UserRead.model_validate(user)}
<<<<<<< HEAD


@router.put("/{user_id}/reminder-preferences", response_model=Envelope[UserRead])
def update_reminder_preferences(
    user_id: UUID,
    payload: ReminderPreferencesUpdate,
    current_user: User | None = Depends(get_optional_current_user),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    _assert_user_access(user_id, current_user)
    with session.begin():
        user = session.get(User, str(user_id))
        if user is None:
            raise BackendError(404, "USER_NOT_FOUND", "The requested customer was not found")
        user.reminder_opt_in = payload.reminder_opt_in
        user.reminder_channel = payload.reminder_channel
        user.reminder_offset_minutes = payload.reminder_offset_minutes
        session.flush()
        result = UserRead.model_validate(user)
    return {"success": True, "message": "Reminder preferences updated", "data": result}
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

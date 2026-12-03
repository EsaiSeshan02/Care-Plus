"""Customer creation and retrieval endpoints."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import User

from ..dependencies import get_database_session
from ..errors import BackendError
from ..schemas import Envelope, UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=Envelope[UserRead], status_code=status.HTTP_201_CREATED)
def create(
    payload: UserCreate,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        if payload.email is not None:
            existing = session.scalar(select(User).where(User.email == str(payload.email)))
            if existing is not None:
                raise BackendError(409, "USER_ALREADY_EXISTS", "A customer with that email already exists")
        user = User(
            full_name=payload.full_name,
            email=str(payload.email) if payload.email is not None else None,
            phone=payload.phone,
        )
        session.add(user)
        session.flush()
        result = UserRead.model_validate(user)
    return {"success": True, "message": "Customer created", "data": result}


@router.get("/{user_id}", response_model=Envelope[UserRead])
def retrieve(
    user_id: UUID,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    user = session.get(User, str(user_id))
    if user is None:
        raise BackendError(404, "USER_NOT_FOUND", "The requested customer was not found")
    return {"success": True, "message": "Customer retrieved", "data": UserRead.model_validate(user)}

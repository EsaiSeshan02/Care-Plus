"""Patient and staff authentication endpoints (register, login, profile)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import User

from ..dependencies import get_database_session, require_authenticated_user
from ..errors import BackendError
from ..schemas import AuthLoginRequest, AuthRegisterRequest, AuthTokenResponse, Envelope, UserRead
from ..services.auth import hash_password, issue_access_token, verify_password
from ..services.retention import record_audit

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=Envelope[AuthTokenResponse], status_code=status.HTTP_201_CREATED)
def register(
    payload: AuthRegisterRequest,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    normalized_email = str(payload.email).strip().lower()
    with session.begin():
        existing = session.scalar(select(User).where(User.email == normalized_email))
        if existing is not None:
            raise BackendError(409, "USER_ALREADY_EXISTS", "An account with that email already exists")

        user = User(
            full_name=payload.full_name,
            email=normalized_email,
            phone=payload.phone,
            role="patient",
            password_hash=hash_password(payload.password),
            is_active=True,
        )
        session.add(user)
        session.flush()
        record_audit(
            session,
            action="user_registered",
            resource_type="user",
            resource_id=user.id,
            actor_user_id=user.id,
            actor_role="patient",
            summary="Patient account registered.",
        )
        token, expires_in = issue_access_token(user)
        result = AuthTokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=expires_in,
            user=UserRead.model_validate(user),
        )
    return {"success": True, "message": "Account registered", "data": result}


@router.post("/login", response_model=Envelope[AuthTokenResponse])
def login(
    payload: AuthLoginRequest,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    normalized_email = str(payload.email).strip().lower()
    with session.begin():
        user = session.scalar(select(User).where(User.email == normalized_email))
        if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
            raise BackendError(401, "INVALID_CREDENTIALS", "Invalid email or password")

        record_audit(
            session,
            action="user_login",
            resource_type="user",
            resource_id=user.id,
            actor_user_id=user.id,
            actor_role=user.role,
            summary=f"Authenticated login ({user.role}).",
        )
        token, expires_in = issue_access_token(user)
        result = AuthTokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=expires_in,
            user=UserRead.model_validate(user),
        )
    return {"success": True, "message": "Signed in", "data": result}


@router.get("/me", response_model=Envelope[UserRead])
def current_profile(current_user: User = Depends(require_authenticated_user)) -> dict[str, Any]:
    return {
        "success": True,
        "message": "Authenticated user profile",
        "data": UserRead.model_validate(current_user),
    }

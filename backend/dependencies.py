<<<<<<< HEAD
"""FastAPI dependencies for database sessions, auth, RBAC, and the AI agent."""
=======
"""FastAPI dependencies for database sessions and the conversational agent."""
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

from __future__ import annotations

from collections.abc import Generator
import hmac

<<<<<<< HEAD
from fastapi import Depends, Header
from sqlalchemy.orm import Session

from database import get_db
from database.models import User

from .config import get_settings
from .errors import BackendError
from .services.agent_service import AgentService
from .services.auth import decode_access_token
=======
from fastapi import Header
from sqlalchemy.orm import Session

from database import get_db

from .services.agent_service import AgentService
from .config import get_settings
from .errors import BackendError
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd


def get_database_session() -> Generator[Session, None, None]:
    """Forward to the existing database session dependency."""

    yield from get_db()


_agent_service = AgentService()


def get_agent_service() -> AgentService:
    """Return the shared agent so conversation context survives HTTP turns."""

    return _agent_service


def require_api_key(api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    """Protect API routes when deployed, while allowing local development."""

    settings = get_settings()
    if not settings.api_key:
        if settings.environment != "development":
            raise BackendError(
                503,
                "API_AUTH_NOT_CONFIGURED",
                "API authentication is not configured",
            )
        return
    if api_key is None or not hmac.compare_digest(api_key, settings.api_key):
        raise BackendError(401, "UNAUTHORIZED", "A valid API key is required")
<<<<<<< HEAD


def _extract_bearer_token(authorization: str | None) -> str | None:
    if not authorization:
        return None
    parts = authorization.strip().split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise BackendError(401, "INVALID_AUTH_HEADER", "Authorization header must use Bearer token")
    return parts[1].strip()


def _load_user_cleanly(session: Session, user_id: str) -> User:
    user = session.get(User, user_id)
    if user is None or not user.is_active:
        session.rollback()
        raise BackendError(401, "USER_INACTIVE", "Authenticated account was not found or is inactive")
    session.expunge(user)
    session.rollback()
    return user


def get_optional_current_user(
    authorization: str | None = Header(default=None, alias="Authorization"),
    session: Session = Depends(get_database_session),
) -> User | None:
    """Resolve the current authenticated User if a Bearer token is supplied."""

    token = _extract_bearer_token(authorization)
    if token is None:
        return None
    claims = decode_access_token(token)
    return _load_user_cleanly(session, str(claims["sub"]))


def require_authenticated_user(
    authorization: str | None = Header(default=None, alias="Authorization"),
    session: Session = Depends(get_database_session),
) -> User:
    """Require a valid Bearer token for an active user."""

    settings = get_settings()
    if settings.environment != "development" and not settings.auth_secret:
        raise BackendError(
            503,
            "PATIENT_AUTH_NOT_CONFIGURED",
            "Patient authentication and record-level authorization are not configured",
        )
    token = _extract_bearer_token(authorization)
    if token is None:
        raise BackendError(401, "AUTH_REQUIRED", "Authentication is required")
    claims = decode_access_token(token)
    return _load_user_cleanly(session, str(claims["sub"]))


def require_patient_authorization(
    authorization: str | None = Header(default=None, alias="Authorization"),
    session: Session = Depends(get_database_session),
) -> User | None:
    """Fail closed in production; enforce Bearer auth in prod and optional Bearer auth in dev."""

    settings = get_settings()
    if settings.environment != "development":
        if not settings.auth_secret:
            raise BackendError(
                503,
                "PATIENT_AUTH_NOT_CONFIGURED",
                "Patient authentication and record-level authorization are not configured",
            )
        return require_authenticated_user(authorization=authorization, session=session)
    return get_optional_current_user(authorization=authorization, session=session)


def require_staff_or_admin(
    current_user: User = Depends(require_authenticated_user),
) -> User:
    """Require an authenticated clinic staff member or administrator."""

    if current_user.role not in {"staff", "admin"}:
        raise BackendError(403, "FORBIDDEN", "Staff or administrator privileges are required")
    return current_user
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

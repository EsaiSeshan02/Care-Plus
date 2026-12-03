"""FastAPI dependencies for database sessions and the conversational agent."""

from __future__ import annotations

from collections.abc import Generator
import hmac

from fastapi import Header
from sqlalchemy.orm import Session

from database import get_db

from .services.agent_service import AgentService
from .config import get_settings
from .errors import BackendError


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

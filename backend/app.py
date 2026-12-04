<<<<<<< HEAD
"""FastAPI application factory, lifespan maintenance scheduler, and error handling."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
=======
"""FastAPI application factory and shared error handling."""

from __future__ import annotations

>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
import logging
from typing import Any

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from .config import get_settings
<<<<<<< HEAD
from .dependencies import get_database_session, require_api_key, require_patient_authorization
from .errors import BackendError
from .routes import admin, agent, appointments, auth, availability, clinic, reminders, services, users, voice
from .schemas import Envelope
from .services.scheduler import maintenance_loop, should_run_scheduler
=======
from .dependencies import get_database_session, require_api_key
from .errors import BackendError
from .routes import agent, appointments, availability, livekit, users
from .schemas import Envelope
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

logger = logging.getLogger(__name__)


def _failure(status_code: int, message: str, error_code: str, data: Any = None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "message": message,
            "data": data,
            "error_code": error_code,
        },
    )


<<<<<<< HEAD
@asynccontextmanager
async def _lifespan(_: FastAPI):
    task: asyncio.Task[None] | None = None
    if should_run_scheduler():
        task = asyncio.create_task(maintenance_loop())
    try:
        yield
    finally:
        if task is not None:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=_lifespan,
    )
=======
def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(title=settings.app_name, version=settings.app_version)

>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    if settings.cors_origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=list(settings.cors_origins),
            allow_credentials=False,
<<<<<<< HEAD
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-API-Key"],
=======
            allow_methods=["GET", "POST", "PUT", "OPTIONS"],
            allow_headers=["Content-Type", "X-API-Key", "Idempotency-Key"],
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        )

    @application.exception_handler(BackendError)
    async def handle_backend_error(_: Request, exc: BackendError) -> JSONResponse:
        return _failure(exc.status_code, exc.message, exc.error_code)

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        safe_errors = [
            {
                "location": [str(part) for part in error.get("loc", ())],
                "message": error.get("msg", "Invalid value"),
                "type": error.get("type", "validation_error"),
            }
            for error in exc.errors()
        ]
        return _failure(422, "Request validation failed", "VALIDATION_ERROR", safe_errors)

    @application.exception_handler(IntegrityError)
    async def handle_integrity_error(_: Request, exc: IntegrityError) -> JSONResponse:
        logger.warning("Database constraint rejected a request (%s)", type(exc).__name__)
        return _failure(409, "The request conflicts with existing data", "DATA_CONFLICT")

    @application.exception_handler(SQLAlchemyError)
    async def handle_database_error(_: Request, exc: SQLAlchemyError) -> JSONResponse:
        logger.error("Database request failed (%s)", type(exc).__name__)
        return _failure(503, "The database is temporarily unavailable", "DATABASE_ERROR")

    @application.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
        logger.error("Unexpected backend error (%s)", type(exc).__name__)
        return _failure(500, "The request could not be completed", "INTERNAL_ERROR")

    @application.get("/health", response_model=Envelope[dict[str, str]])
    def health(session: Session = Depends(get_database_session)) -> dict[str, Any]:
        session.execute(text("SELECT 1"))
        return {
            "success": True,
            "message": "Care-Plus API is running",
            "data": {"status": "ok", "database": "ok"},
        }

    protected = [Depends(require_api_key)]
<<<<<<< HEAD
    patient_protected = [*protected, Depends(require_patient_authorization)]
    application.include_router(
        auth.router,
        prefix=settings.api_prefix,
        dependencies=protected,
    )
    application.include_router(
        appointments.router,
        prefix=settings.api_prefix,
        dependencies=patient_protected,
    )
    application.include_router(
        reminders.router,
        prefix=settings.api_prefix,
        dependencies=patient_protected,
    )
    application.include_router(
        availability.router,
        prefix=settings.api_prefix,
        dependencies=protected,
    )
    application.include_router(
        services.router,
        prefix=settings.api_prefix,
        dependencies=protected,
    )
    application.include_router(
        clinic.router,
        prefix=settings.api_prefix,
        dependencies=protected,
    )
    application.include_router(
        voice.router,
        prefix=settings.api_prefix,
        dependencies=protected,
    )
    application.include_router(
        users.router,
        prefix=settings.api_prefix,
        dependencies=patient_protected,
    )
    application.include_router(
        agent.router,
        prefix=settings.api_prefix,
        dependencies=patient_protected,
    )
    application.include_router(
        admin.router,
        prefix=settings.api_prefix,
        dependencies=protected,
    )
=======
    application.include_router(appointments.router, prefix=settings.api_prefix, dependencies=protected)
    application.include_router(availability.router, prefix=settings.api_prefix, dependencies=protected)
    application.include_router(users.router, prefix=settings.api_prefix, dependencies=protected)
    application.include_router(agent.router, prefix=settings.api_prefix, dependencies=protected)
    application.include_router(livekit.router, prefix=settings.api_prefix, dependencies=protected)
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    return application


app = create_app()

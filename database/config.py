"""Database URL configuration, engine setup, and session management."""

from __future__ import annotations

import logging
import os
from collections.abc import Generator
from contextlib import contextmanager
from typing import Callable

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

logger = logging.getLogger(__name__)


class DatabaseConfigurationError(RuntimeError):
    """Raised when the database configuration is invalid."""


class DatabaseConnectionError(RuntimeError):
    """Raised when the configured database cannot be reached or initialized."""


def get_database_url() -> str:
    """Read the connection URL from the environment.

    SQLite is the local-development default. Production deployments should set
    ``DATABASE_URL`` to their PostgreSQL connection URL through the environment.
    """

    url = os.getenv("DATABASE_URL", "sqlite:///./care_plus.db").strip()
    if not url:
        raise DatabaseConfigurationError("DATABASE_URL must not be empty")
    return url


def create_database_engine(database_url: str | None = None) -> Engine:
    """Create an engine with safe SQLite defaults and foreign-key enforcement."""

    url = (database_url or get_database_url()).strip()
    if not url:
        raise DatabaseConfigurationError("DATABASE_URL must not be empty")

    engine_options: dict[str, object] = {"pool_pre_ping": True}
    if url.startswith("sqlite:"):
        engine_options["connect_args"] = {"check_same_thread": False}

    try:
        engine = create_engine(url, **engine_options)
    except (SQLAlchemyError, ValueError) as exc:
        raise DatabaseConfigurationError("Could not create the database engine") from exc

    if url.startswith("sqlite:"):
        from sqlalchemy import event

        @event.listens_for(engine, "connect")
        def _enable_sqlite_foreign_keys(dbapi_connection: object, _: object) -> None:
            cursor = dbapi_connection.cursor()  # type: ignore[attr-defined]
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


engine = create_database_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Yield a request-scoped session and always close it.

    This generator can be used as a FastAPI dependency. Transaction boundaries
    remain explicit: callers commit successful writes and roll back failures.
    """

    session = SessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@contextmanager
def session_scope(
    session_factory: Callable[[], Session] = SessionLocal,
) -> Generator[Session, None, None]:
    """Provide a session with automatic commit, rollback, and close behavior."""

    session = session_factory()
    try:
        with session.begin():
            yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def verify_database_connection(database_engine: Engine | None = None) -> None:
    """Raise ``DatabaseConnectionError`` if a simple database query fails."""

    active_engine = database_engine or engine
    try:
        with active_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        logger.error("Database connection check failed (%s)", type(exc).__name__)
        raise DatabaseConnectionError("Could not connect to the configured database") from exc


def initialize_database(
    database_engine: Engine | None = None,
    *,
    create_tables: bool = False,
) -> None:
    """Check connectivity and optionally create tables for local/test use.

    Production schema changes should be applied through Alembic migrations;
    ``create_tables=True`` is intended for simple local runs and tests.
    """

    from .models import Base

    active_engine = database_engine or engine
    verify_database_connection(active_engine)
    if create_tables:
        try:
            Base.metadata.create_all(bind=active_engine)
        except SQLAlchemyError as exc:
            logger.error("Database initialization failed (%s)", type(exc).__name__)
            raise DatabaseConnectionError("Could not initialize the database schema") from exc

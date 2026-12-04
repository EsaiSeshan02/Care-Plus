"""Background periodic runner for due appointment reminders and data retention."""

from __future__ import annotations

import asyncio
import logging
import os

from database import SessionLocal, session_scope

from ..config import get_settings
from .reminders import process_due_reminders
from .retention import purge_expired_conversations

logger = logging.getLogger(__name__)


async def maintenance_loop(interval_seconds: int = 300) -> None:
    """Periodically process due reminders and expired conversation retention."""

    while True:
        try:
            settings = get_settings()
            with session_scope(SessionLocal) as session:
                process_due_reminders(session)
                purge_expired_conversations(
                    session,
                    retention_days=settings.conversation_retention_days,
                )
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.warning("Background maintenance cycle skipped (%s)", type(exc).__name__)
        await asyncio.sleep(interval_seconds)


def should_run_scheduler() -> bool:
    if os.getenv("PYTEST_CURRENT_TEST"):
        return False
    return os.getenv("CARE_PLUS_ENABLE_SCHEDULER", "true").strip().lower() in {"1", "true", "yes"}

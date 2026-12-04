"""Retention policy execution for conversation logs and audit recording."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from database.models import AuditLog, Conversation, ToolExecutionLog

logger = logging.getLogger(__name__)


def record_audit(
    session: Session,
    *,
    action: str,
    resource_type: str,
    summary: str,
    resource_id: str | None = None,
    actor_user_id: str | None = None,
    actor_role: str = "system",
) -> AuditLog:
    entry = AuditLog(
        actor_user_id=actor_user_id,
        actor_role=actor_role,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        summary=summary,
    )
    session.add(entry)
    session.flush()
    return entry


def purge_expired_conversations(
    session: Session,
    *,
    retention_days: int,
    now: datetime | None = None,
) -> dict[str, int]:
    """Delete conversation turns and linked tool logs older than retention_days."""

    if retention_days <= 0:
        return {"conversations_deleted": 0, "tool_logs_deleted": 0}
    cutoff = (now or datetime.now(timezone.utc)) - timedelta(days=retention_days)

    deleted_logs = session.execute(
        delete(ToolExecutionLog).where(ToolExecutionLog.created_at < cutoff)
    ).rowcount or 0
    deleted_convs = session.execute(
        delete(Conversation).where(Conversation.created_at < cutoff)
    ).rowcount or 0

    if deleted_logs or deleted_convs:
        record_audit(
            session,
            action="retention_purge",
            resource_type="conversation",
            summary=f"Purged {deleted_convs} expired conversations and {deleted_logs} tool logs older than {retention_days} days.",
        )
    session.flush()
    return {"conversations_deleted": deleted_convs, "tool_logs_deleted": deleted_logs}

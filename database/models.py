"""SQLAlchemy ORM models shared by Care-Plus persistence components."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    true,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def new_id() -> str:
    """Generate an ID portable across PostgreSQL and SQLite."""

    return str(uuid.uuid4())


class Base(DeclarativeBase):
    """Base class for all ORM models."""


class TimestampMixin:
    """Standard server-managed timestamps for mutable domain records."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class User(TimestampMixin, Base):
    """A patient or account holder."""

    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint("length(trim(full_name)) > 0", name="ck_users_full_name"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

    appointments: Mapped[list[Appointment]] = relationship(back_populates="user")
    conversations: Mapped[list[Conversation]] = relationship(back_populates="user")


class Service(TimestampMixin, Base):
    """An appointment type offered by the care provider."""

    __tablename__ = "services"
    __table_args__ = (
        UniqueConstraint("name", name="uq_services_name"),
        CheckConstraint("length(trim(name)) > 0", name="ck_services_name"),
        CheckConstraint("duration_minutes > 0", name="ck_services_duration_positive"),
        CheckConstraint("price_cents IS NULL OR price_cents >= 0", name="ck_services_price_nonnegative"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    price_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

    time_slots: Mapped[list[TimeSlot]] = relationship(back_populates="service")
    appointments: Mapped[list[Appointment]] = relationship(back_populates="service")


class TimeSlot(TimestampMixin, Base):
    """An explicitly offered window for a service."""

    __tablename__ = "time_slots"
    __table_args__ = (
        UniqueConstraint("service_id", "starts_at", name="uq_time_slots_service_start"),
        CheckConstraint("starts_at < ends_at", name="ck_time_slots_start_before_end"),
        CheckConstraint("capacity > 0", name="ck_time_slots_capacity_positive"),
        CheckConstraint("booked_count >= 0 AND booked_count <= capacity", name="ck_time_slots_booked_count"),
        Index("ix_time_slots_starts_at", "starts_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    service_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("services.id", ondelete="RESTRICT"),
        nullable=False,
    )
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    booked_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

    service: Mapped[Service] = relationship(back_populates="time_slots")
    appointments: Mapped[list[Appointment]] = relationship(back_populates="time_slot")


class Appointment(TimestampMixin, Base):
    """A scheduled patient appointment."""

    __tablename__ = "appointments"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'cancelled', 'completed')",
            name="ck_appointments_status",
        ),
        CheckConstraint("length(trim(patient_name)) > 0", name="ck_appointments_patient_name"),
        UniqueConstraint("idempotency_key", name="uq_appointments_idempotency_key"),
        Index("ix_appointments_user_status", "user_id", "status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    service_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("services.id", ondelete="RESTRICT"),
        nullable=False,
    )
    time_slot_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("time_slots.id", ondelete="RESTRICT"),
        nullable=False,
    )
    patient_name: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="confirmed", server_default="confirmed")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(128), nullable=True)

    user: Mapped[User | None] = relationship(back_populates="appointments")
    service: Mapped[Service] = relationship(back_populates="appointments")
    time_slot: Mapped[TimeSlot] = relationship(back_populates="appointments")


class Conversation(TimestampMixin, Base):
    """One user, assistant, or tool message within an agent session."""

    __tablename__ = "conversations"
    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant', 'system', 'tool')", name="ck_conversations_role"),
        CheckConstraint("length(trim(session_id)) > 0", name="ck_conversations_session_id"),
        Index("ix_conversations_session_created", "session_id", "created_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    session_id: Mapped[str] = mapped_column(String(128), nullable=False)
    user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    extra_data: Mapped[dict[str, Any]] = mapped_column("metadata", JSON, nullable=False, default=dict)

    user: Mapped[User | None] = relationship(back_populates="conversations")


class ToolExecutionLog(TimestampMixin, Base):
    """Audit record for a backend tool invocation and its result envelope."""

    __tablename__ = "tool_execution_logs"
    __table_args__ = (
        CheckConstraint("length(trim(session_id)) > 0", name="ck_tool_logs_session_id"),
        CheckConstraint("duration_ms IS NULL OR duration_ms >= 0", name="ck_tool_logs_duration"),
        UniqueConstraint("idempotency_key", name="uq_tool_logs_idempotency_key"),
        Index("ix_tool_logs_session_created", "session_id", "created_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    session_id: Mapped[str] = mapped_column(String(128), nullable=False)
    conversation_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("conversations.id", ondelete="SET NULL"),
        nullable=True,
    )
    tool_name: Mapped[str] = mapped_column(String(100), nullable=False)
    parameters: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    result: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    success: Mapped[bool] = mapped_column(Boolean, nullable=False)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(128), nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    conversation: Mapped[Conversation | None] = relationship()

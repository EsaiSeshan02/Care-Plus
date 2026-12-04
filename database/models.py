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
<<<<<<< HEAD
    """A patient, staff member, or clinic administrator."""
=======
    """A patient or account holder."""
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint("length(trim(full_name)) > 0", name="ck_users_full_name"),
<<<<<<< HEAD
        CheckConstraint("role IN ('patient', 'staff', 'admin')", name="ck_users_role"),
        CheckConstraint("reminder_channel IN ('email', 'sms', 'in_app')", name="ck_users_reminder_channel"),
        CheckConstraint("reminder_offset_minutes > 0", name="ck_users_reminder_offset_positive"),
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
<<<<<<< HEAD
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="patient", server_default="patient")
    password_hash: Mapped[str | None] = mapped_column(String(256), nullable=True)
    reminder_opt_in: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())
    reminder_channel: Mapped[str] = mapped_column(String(20), nullable=False, default="email", server_default="email")
    reminder_offset_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=1440, server_default="1440")
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

    appointments: Mapped[list[Appointment]] = relationship(back_populates="user")
    conversations: Mapped[list[Conversation]] = relationship(back_populates="user")
<<<<<<< HEAD
    reminders: Mapped[list[AppointmentReminder]] = relationship(back_populates="user")


class Department(TimestampMixin, Base):
    """A medical department at the Care Plus clinic."""

    __tablename__ = "departments"
    __table_args__ = (
        UniqueConstraint("name", name="uq_departments_name"),
        UniqueConstraint("slug", name="uq_departments_slug"),
        CheckConstraint("length(trim(name)) > 0", name="ck_departments_name"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    floor_location: Mapped[str | None] = mapped_column(String(80), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

    doctors: Mapped[list[Doctor]] = relationship(back_populates="department")
    services: Mapped[list[Service]] = relationship(back_populates="department")


class DoctorService(Base):
    """Association linking doctors to the consultation services they provide."""

    __tablename__ = "doctor_services"

    doctor_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("doctors.id", ondelete="CASCADE"),
        primary_key=True,
    )
    service_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("services.id", ondelete="CASCADE"),
        primary_key=True,
    )


class Doctor(TimestampMixin, Base):
    """A clinic doctor profile and consultation schedule."""

    __tablename__ = "doctors"
    __table_args__ = (
        CheckConstraint("length(trim(full_name)) > 0", name="ck_doctors_full_name"),
        CheckConstraint("appointment_duration_minutes > 0", name="ck_doctors_duration_positive"),
        CheckConstraint(
            "consultation_fee_cents IS NULL OR consultation_fee_cents >= 0",
            name="ck_doctors_fee_nonnegative",
        ),
        CheckConstraint(
            "availability_status IN ('available', 'on_leave', 'unavailable')",
            name="ck_doctors_availability_status",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    profile_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    qualification: Mapped[str] = mapped_column(String(200), nullable=False)
    specialization: Mapped[str] = mapped_column(String(160), nullable=False)
    experience_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
    department_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )
    available_days: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    start_time: Mapped[str] = mapped_column(String(10), nullable=False, default="09:00")
    end_time: Mapped[str] = mapped_column(String(10), nullable=False, default="17:00")
    break_start: Mapped[str | None] = mapped_column(String(10), nullable=True)
    break_end: Mapped[str | None] = mapped_column(String(10), nullable=True)
    appointment_duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30, server_default="30")
    consultation_fee_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    availability_status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="available",
        server_default="available",
    )
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

    department: Mapped[Department | None] = relationship(back_populates="doctors")
    services: Mapped[list[Service]] = relationship(
        secondary="doctor_services",
        back_populates="doctors",
    )
    time_slots: Mapped[list[TimeSlot]] = relationship(back_populates="doctor")
    appointments: Mapped[list[Appointment]] = relationship(back_populates="doctor")
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd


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
<<<<<<< HEAD
    department_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    price_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

<<<<<<< HEAD
    department: Mapped[Department | None] = relationship(back_populates="services")
    doctors: Mapped[list[Doctor]] = relationship(
        secondary="doctor_services",
        back_populates="services",
    )
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    time_slots: Mapped[list[TimeSlot]] = relationship(back_populates="service")
    appointments: Mapped[list[Appointment]] = relationship(back_populates="service")


class TimeSlot(TimestampMixin, Base):
<<<<<<< HEAD
    """An explicitly offered window for a service (optionally tied to a specific doctor)."""

    __tablename__ = "time_slots"
    __table_args__ = (
        UniqueConstraint("service_id", "doctor_id", "starts_at", name="uq_time_slots_service_doctor_start"),
=======
    """An explicitly offered window for a service."""

    __tablename__ = "time_slots"
    __table_args__ = (
        UniqueConstraint("service_id", "starts_at", name="uq_time_slots_service_start"),
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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
<<<<<<< HEAD
    doctor_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("doctors.id", ondelete="SET NULL"),
        nullable=True,
    )
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    booked_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

    service: Mapped[Service] = relationship(back_populates="time_slots")
<<<<<<< HEAD
    doctor: Mapped[Doctor | None] = relationship(back_populates="time_slots")
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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
<<<<<<< HEAD
    doctor_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("doctors.id", ondelete="SET NULL"),
        nullable=True,
    )
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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
<<<<<<< HEAD
    doctor: Mapped[Doctor | None] = relationship(back_populates="appointments")
    time_slot: Mapped[TimeSlot] = relationship(back_populates="appointments")
    reminders: Mapped[list[AppointmentReminder]] = relationship(
        back_populates="appointment",
        cascade="all, delete-orphan",
    )
=======
    time_slot: Mapped[TimeSlot] = relationship(back_populates="appointments")
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd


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
<<<<<<< HEAD


class ClinicProfile(TimestampMixin, Base):
    """Structured clinic profile, hours, contacts, facilities, and policies."""

    __tablename__ = "clinic_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(120), nullable=False, default="Care Plus")
    introduction: Mapped[str | None] = mapped_column(Text, nullable=True)
    history: Mapped[str | None] = mapped_column(Text, nullable=True)
    mission: Mapped[str | None] = mapped_column(Text, nullable=True)
    vision: Mapped[str | None] = mapped_column(Text, nullable=True)
    philosophy: Mapped[str | None] = mapped_column(Text, nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    phone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    emergency_phone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    opening_hours: Mapped[str | None] = mapped_column(String(200), nullable=True)
    weekly_holidays: Mapped[str | None] = mapped_column(String(200), nullable=True)
    timezone_offset: Mapped[str] = mapped_column(String(16), nullable=False, default="+00:00", server_default="+00:00")
    facilities: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    appointment_procedure: Mapped[str | None] = mapped_column(Text, nullable=True)
    appointment_policy: Mapped[str | None] = mapped_column(Text, nullable=True)
    cancellation_policy: Mapped[str | None] = mapped_column(Text, nullable=True)
    rescheduling_policy: Mapped[str | None] = mapped_column(Text, nullable=True)
    registration_requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    payment_info: Mapped[str | None] = mapped_column(Text, nullable=True)


class KnowledgeDocument(TimestampMixin, Base):
    """Approved clinic policy or descriptive knowledge-base document."""

    __tablename__ = "knowledge_documents"
    __table_args__ = (
        UniqueConstraint("source_key", name="uq_knowledge_documents_source_key"),
        CheckConstraint("length(trim(title)) > 0", name="ck_knowledge_documents_title"),
        CheckConstraint("length(trim(source_key)) > 0", name="ck_knowledge_documents_source_key"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False, default="general", server_default="general")
    source_key: Mapped[str] = mapped_column(String(160), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())


class FAQ(TimestampMixin, Base):
    """Structured frequently asked question and verified clinic answer."""

    __tablename__ = "faqs"
    __table_args__ = (
        CheckConstraint("length(trim(question)) > 0", name="ck_faqs_question"),
        CheckConstraint("length(trim(answer)) > 0", name="ck_faqs_answer"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    question: Mapped[str] = mapped_column(String(300), nullable=False)
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False, default="general", server_default="general")
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())


class AppointmentReminder(TimestampMixin, Base):
    """Scheduled reminder record for an upcoming confirmed appointment."""

    __tablename__ = "appointment_reminders"
    __table_args__ = (
        UniqueConstraint("appointment_id", "offset_minutes", "channel", name="uq_appointment_reminder_key"),
        CheckConstraint("offset_minutes > 0", name="ck_reminders_offset_positive"),
        CheckConstraint("channel IN ('email', 'sms', 'in_app')", name="ck_reminders_channel"),
        CheckConstraint(
            "status IN ('scheduled', 'sent', 'cancelled', 'failed_unconfigured', 'skipped')",
            name="ck_reminders_status",
        ),
        Index("ix_reminders_status_remind_at", "status", "remind_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    appointment_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("appointments.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    remind_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    offset_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=1440)
    channel: Mapped[str] = mapped_column(String(20), nullable=False, default="email")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="scheduled", server_default="scheduled")
    provider_configured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    appointment: Mapped[Appointment] = relationship(back_populates="reminders")
    user: Mapped[User | None] = relationship(back_populates="reminders")


class HandoffRequest(TimestampMixin, Base):
    """Escalated patient conversation awaiting human clinic staff follow-up."""

    __tablename__ = "handoff_requests"
    __table_args__ = (
        CheckConstraint("status IN ('open', 'in_progress', 'resolved')", name="ck_handoffs_status"),
        CheckConstraint("length(trim(session_id)) > 0", name="ck_handoffs_session_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    session_id: Mapped[str] = mapped_column(String(128), nullable=False)
    user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    patient_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open", server_default="open")
    staff_notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class AuditLog(TimestampMixin, Base):
    """Security and administrative audit trail."""

    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    actor_user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    actor_role: Mapped[str] = mapped_column(String(20), nullable=False, default="system")
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(60), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

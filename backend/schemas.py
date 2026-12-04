"""Pydantic input and output contracts for the REST API."""

from __future__ import annotations

from datetime import datetime, timezone
<<<<<<< HEAD
from typing import Any, Generic, Literal, TypeVar
=======
import re
from typing import Any, Generic, TypeVar
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

<<<<<<< HEAD
=======
_SAFE_LIVEKIT_IDENTIFIER = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{2,63}$")
_RESERVED_IDENTITY_PREFIXES = ("agent-", "voxmate-", "system-", "admin-")

>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
T = TypeVar("T")


class Envelope(BaseModel, Generic[T]):
    """Consistent JSON envelope for all API responses."""

    success: bool
    message: str
    data: T | None = None
    error_code: str | None = None


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=7, max_length=32)

    @field_validator("phone")
    @classmethod
    def validate_phone_characters(cls, value: str | None) -> str | None:
<<<<<<< HEAD
        if value is not None and not all(
            character.isdigit() or character in "+()- ." for character in value
        ):
=======
        if value is not None and not all(character.isdigit() or character in "+()- ."
                                         for character in value):
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            raise ValueError("Phone number contains unsupported characters")
        return value


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: EmailStr | None
    phone: str | None
<<<<<<< HEAD
    role: str = "patient"
    reminder_opt_in: bool = True
    reminder_channel: str = "email"
    reminder_offset_minutes: int = 1440
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    is_active: bool
    created_at: datetime
    updated_at: datetime


<<<<<<< HEAD
class ServiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    department_id: UUID | None = None
    name: str
    description: str | None
    duration_minutes: int
    price_cents: int | None


class DepartmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    floor_location: str | None = Field(default=None, max_length=80)
    is_active: bool = True


class DepartmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    description: str | None
    floor_location: str | None
    is_active: bool


class DoctorCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    full_name: str = Field(min_length=2, max_length=120)
    profile_image_url: str | None = Field(default=None, max_length=500)
    qualification: str = Field(min_length=2, max_length=200)
    specialization: str = Field(min_length=2, max_length=160)
    experience_years: int | None = Field(default=None, ge=0, le=80)
    department_id: UUID | None = None
    available_days: list[str] = Field(default_factory=list)
    start_time: str = Field(default="09:00", max_length=10)
    end_time: str = Field(default="17:00", max_length=10)
    break_start: str | None = Field(default=None, max_length=10)
    break_end: str | None = Field(default=None, max_length=10)
    appointment_duration_minutes: int = Field(default=30, ge=5, le=240)
    consultation_fee_cents: int | None = Field(default=None, ge=0)
    availability_status: Literal["available", "on_leave", "unavailable"] = "available"
    bio: str | None = Field(default=None, max_length=2000)
    service_ids: list[UUID] = Field(default_factory=list)
    is_active: bool = True


class DoctorUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    profile_image_url: str | None = Field(default=None, max_length=500)
    qualification: str | None = Field(default=None, min_length=2, max_length=200)
    specialization: str | None = Field(default=None, min_length=2, max_length=160)
    experience_years: int | None = Field(default=None, ge=0, le=80)
    department_id: UUID | None = None
    available_days: list[str] | None = None
    start_time: str | None = Field(default=None, max_length=10)
    end_time: str | None = Field(default=None, max_length=10)
    break_start: str | None = Field(default=None, max_length=10)
    break_end: str | None = Field(default=None, max_length=10)
    appointment_duration_minutes: int | None = Field(default=None, ge=5, le=240)
    consultation_fee_cents: int | None = Field(default=None, ge=0)
    availability_status: Literal["available", "on_leave", "unavailable"] | None = None
    bio: str | None = Field(default=None, max_length=2000)
    service_ids: list[UUID] | None = None
    is_active: bool | None = None


class DoctorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    profile_image_url: str | None
    qualification: str
    specialization: str
    experience_years: int | None
    department_id: UUID | None
    department_name: str | None = None
    available_days: list[str]
    start_time: str
    end_time: str
    break_start: str | None
    break_end: str | None
    appointment_duration_minutes: int
    consultation_fee_cents: int | None
    availability_status: str
    bio: str | None
    is_active: bool
    service_ids: list[UUID] = Field(default_factory=list)
    service_names: list[str] = Field(default_factory=list)


class ClinicProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=2, max_length=120)
    introduction: str | None = Field(default=None, max_length=4000)
    history: str | None = Field(default=None, max_length=4000)
    mission: str | None = Field(default=None, max_length=2000)
    vision: str | None = Field(default=None, max_length=2000)
    philosophy: str | None = Field(default=None, max_length=2000)
    address: str | None = Field(default=None, max_length=1000)
    phone: str | None = Field(default=None, max_length=64)
    emergency_phone: str | None = Field(default=None, max_length=64)
    email: str | None = Field(default=None, max_length=320)
    opening_hours: str | None = Field(default=None, max_length=200)
    weekly_holidays: str | None = Field(default=None, max_length=200)
    timezone_offset: str | None = Field(default=None, max_length=16)
    facilities: list[dict[str, Any]] | None = None
    appointment_procedure: str | None = Field(default=None, max_length=2000)
    appointment_policy: str | None = Field(default=None, max_length=2000)
    cancellation_policy: str | None = Field(default=None, max_length=2000)
    rescheduling_policy: str | None = Field(default=None, max_length=2000)
    registration_requirements: str | None = Field(default=None, max_length=2000)
    payment_info: str | None = Field(default=None, max_length=2000)


class ClinicProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    introduction: str | None
    history: str | None
    mission: str | None
    vision: str | None
    philosophy: str | None
    address: str | None
    phone: str | None
    emergency_phone: str | None
    email: str | None
    opening_hours: str | None
    weekly_holidays: str | None
    timezone_offset: str
    facilities: list[dict[str, Any]]
    appointment_procedure: str | None
    appointment_policy: str | None
    cancellation_policy: str | None
    rescheduling_policy: str | None
    registration_requirements: str | None
    payment_info: str | None


class KnowledgeDocumentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=2, max_length=200)
    category: str = Field(default="general", min_length=2, max_length=80)
    source_key: str = Field(min_length=2, max_length=160)
    content: str = Field(min_length=5, max_length=50000)
    is_approved: bool = True
    is_active: bool = True


class KnowledgeDocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    category: str
    source_key: str
    content: str
    is_approved: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime


class FAQCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    question: str = Field(min_length=3, max_length=300)
    answer: str = Field(min_length=3, max_length=4000)
    category: str = Field(default="general", min_length=2, max_length=80)
    display_order: int = Field(default=0, ge=0, le=10000)
    is_active: bool = True


class FAQRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    question: str
    answer: str
    category: str
    display_order: int
    is_active: bool


=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
class AppointmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    service_id: UUID
    time_slot_id: UUID
<<<<<<< HEAD
    doctor_id: UUID | None = None
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    user_id: UUID | None = None
    patient_name: str | None = Field(default=None, min_length=2, max_length=120)
    notes: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def require_patient_identity(self) -> "AppointmentCreate":
        if self.user_id is None and not self.patient_name:
            raise ValueError("Provide either user_id or patient_name")
        return self


class AppointmentReschedule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    time_slot_id: UUID


class AppointmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID | None
    service_id: UUID
<<<<<<< HEAD
    doctor_id: UUID | None = None
    doctor_name: str | None = None
    service_name: str | None = None
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    time_slot_id: UUID
    patient_name: str
    status: str
    notes: str | None
    starts_at: datetime
    ends_at: datetime
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="before")
    @classmethod
    def flatten_appointment_slot(cls, value: Any) -> Any:
        if isinstance(value, dict):
            return value
        if hasattr(value, "time_slot"):
            return {
                "id": value.id,
                "user_id": value.user_id,
                "service_id": value.service_id,
<<<<<<< HEAD
                "doctor_id": getattr(value, "doctor_id", None) or getattr(value.time_slot, "doctor_id", None),
                "doctor_name": value.doctor.full_name if getattr(value, "doctor", None) else None,
                "service_name": value.service.name if getattr(value, "service", None) else None,
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                "time_slot_id": value.time_slot_id,
                "patient_name": value.patient_name,
                "status": value.status,
                "notes": value.notes,
                "starts_at": value.time_slot.starts_at,
                "ends_at": value.time_slot.ends_at,
                "created_at": value.created_at,
                "updated_at": value.updated_at,
            }
        return value

    @field_validator("starts_at", "ends_at", "created_at", "updated_at", mode="before")
    @classmethod
    def normalize_sqlite_timestamps(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class AvailabilityQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start_at: datetime
    end_at: datetime
    service_id: UUID | None = None
<<<<<<< HEAD
    doctor_id: UUID | None = None
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    limit: int = Field(default=100, ge=1, le=500)

    @field_validator("start_at", "end_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Date/time values must include a timezone offset")
        return value

    @model_validator(mode="after")
    def validate_range(self) -> "AvailabilityQuery":
        if self.start_at >= self.end_at:
            raise ValueError("start_at must be earlier than end_at")
        return self


class AvailabilityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    time_slot_id: UUID
    service_id: UUID
    service_name: str
<<<<<<< HEAD
    doctor_id: UUID | None = None
    doctor_name: str | None = None
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    starts_at: datetime
    ends_at: datetime
    capacity: int
    remaining_capacity: int

    @field_validator("starts_at", "ends_at", mode="before")
    @classmethod
    def normalize_sqlite_timestamps(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class AgentTurnRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    session_id: str = Field(min_length=1, max_length=128)
    message: str = Field(min_length=1, max_length=10000)
    user_id: str | None = Field(default=None, max_length=36)
    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentTurnRead(BaseModel):
    success: bool
    intent: str
    message: str
    data: dict[str, Any]
    needs_confirmation: bool
    missing_slots: list[str]
    error_code: str | None = None


<<<<<<< HEAD
class AuthRegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, min_length=7, max_length=32)
    password: str = Field(min_length=8, max_length=128)


class AuthLoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserRead


class ReminderPreferencesUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reminder_opt_in: bool = True
    reminder_channel: Literal["email", "sms", "in_app"] = "email"
    reminder_offset_minutes: int = Field(default=1440, ge=15, le=10080)


class ReminderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    appointment_id: UUID
    user_id: UUID | None
    remind_at: datetime
    offset_minutes: int
    channel: str
    status: str
    provider_configured: bool
    sent_at: datetime | None
    error_message: str | None
    created_at: datetime

    @field_validator("remind_at", "sent_at", "created_at", mode="before")
    @classmethod
    def normalize_reminder_timestamps(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class ServiceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=120)
    department_id: UUID | None = None
    description: str | None = Field(default=None, max_length=2000)
    duration_minutes: int = Field(default=30, ge=5, le=240)
    price_cents: int | None = Field(default=None, ge=0)
    is_active: bool = True


class TimeSlotGenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    service_id: UUID
    doctor_id: UUID
    start_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    days: int = Field(default=7, ge=1, le=60)
    timezone_offset: str = Field(default="+00:00", max_length=16)
    capacity: int = Field(default=1, ge=1, le=20)


class HandoffRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    session_id: str
    user_id: UUID | None
    patient_name: str | None
    reason: str
    status: str
    staff_notes: str | None
    created_at: datetime
    updated_at: datetime


class HandoffUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    status: Literal["open", "in_progress", "resolved"]
    staff_notes: str | None = Field(default=None, max_length=2000)


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    actor_user_id: UUID | None
    actor_role: str
    action: str
    resource_type: str
    resource_id: str | None
    summary: str
    created_at: datetime
=======
class LiveKitTokenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    room_name: str | None = Field(default=None, min_length=3, max_length=64)
    participant_identity: str | None = Field(default=None, min_length=3, max_length=64)
    participant_name: str | None = Field(default=None, min_length=1, max_length=80)

    @field_validator("room_name")
    @classmethod
    def validate_room_name(cls, value: str | None) -> str | None:
        if value is not None and not _SAFE_LIVEKIT_IDENTIFIER.fullmatch(value):
            raise ValueError(
                "room_name must be 3-64 alphanumeric characters, hyphens, or underscores"
            )
        return value

    @field_validator("participant_identity")
    @classmethod
    def validate_participant_identity(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not _SAFE_LIVEKIT_IDENTIFIER.fullmatch(value):
            raise ValueError(
                "participant_identity must be 3-64 alphanumeric characters, hyphens, or underscores"
            )
        lowered = value.lower()
        if lowered.startswith(_RESERVED_IDENTITY_PREFIXES):
            raise ValueError("participant_identity uses a reserved prefix")
        return value


class LiveKitTokenRead(BaseModel):
    server_url: str
    participant_token: str
    room_name: str
    participant_identity: str
    expires_at: datetime
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

"""Pydantic input and output contracts for the REST API."""

from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any, Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

_SAFE_LIVEKIT_IDENTIFIER = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{2,63}$")
_RESERVED_IDENTITY_PREFIXES = ("agent-", "voxmate-", "system-", "admin-")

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
        if value is not None and not all(character.isdigit() or character in "+()- ."
                                         for character in value):
            raise ValueError("Phone number contains unsupported characters")
        return value


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: EmailStr | None
    phone: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class AppointmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    service_id: UUID
    time_slot_id: UUID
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

"""Database-backed clinic, department, doctor, and FAQ queries."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from database.models import FAQ, ClinicProfile, Department, Doctor, Service, TimeSlot

from ..errors import BackendError
from ..schemas import DoctorRead


def serialize_doctor(doctor: Doctor) -> DoctorRead:
    return DoctorRead(
        id=doctor.id,
        full_name=doctor.full_name,
        profile_image_url=doctor.profile_image_url,
        qualification=doctor.qualification,
        specialization=doctor.specialization,
        experience_years=doctor.experience_years,
        department_id=doctor.department_id,
        department_name=doctor.department.name if doctor.department else None,
        available_days=list(doctor.available_days or []),
        start_time=doctor.start_time,
        end_time=doctor.end_time,
        break_start=doctor.break_start,
        break_end=doctor.break_end,
        appointment_duration_minutes=doctor.appointment_duration_minutes,
        consultation_fee_cents=doctor.consultation_fee_cents,
        availability_status=doctor.availability_status,
        bio=doctor.bio,
        is_active=doctor.is_active,
        service_ids=[svc.id for svc in doctor.services],
        service_names=[svc.name for svc in doctor.services],
    )


def get_clinic_profile(session: Session) -> ClinicProfile | None:
    return session.scalar(select(ClinicProfile).limit(1))


def list_departments(session: Session, *, include_inactive: bool = False) -> list[Department]:
    stmt = select(Department).order_by(Department.name)
    if not include_inactive:
        stmt = stmt.where(Department.is_active.is_(True))
    return list(session.scalars(stmt).all())


def list_doctors(
    session: Session,
    *,
    department_id: str | None = None,
    specialization: str | None = None,
    available_day: str | None = None,
    service_id: str | None = None,
    query: str | None = None,
    include_inactive: bool = False,
) -> list[Doctor]:
    stmt = (
        select(Doctor)
        .options(selectinload(Doctor.department), selectinload(Doctor.services))
        .order_by(Doctor.full_name)
    )
    if not include_inactive:
        stmt = stmt.where(Doctor.is_active.is_(True))
    if department_id:
        stmt = stmt.where(Doctor.department_id == department_id)

    doctors = list(session.scalars(stmt).all())
    if specialization:
        spec_lower = specialization.strip().lower()
        doctors = [
            doc
            for doc in doctors
            if spec_lower in doc.specialization.lower()
            or (doc.department and spec_lower in doc.department.name.lower())
        ]
    if available_day:
        day_lower = available_day.strip().lower()
        doctors = [
            doc
            for doc in doctors
            if any(day_lower == d.strip().lower() for d in (doc.available_days or []))
        ]
    if service_id:
        doctors = [doc for doc in doctors if any(svc.id == service_id for svc in doc.services)]
    if query:
        q_lower = query.strip().lower()
        doctors = [
            doc
            for doc in doctors
            if q_lower in doc.full_name.lower()
            or q_lower in doc.specialization.lower()
            or q_lower in doc.qualification.lower()
            or (doc.department and q_lower in doc.department.name.lower())
        ]
    return doctors


def get_doctor_detail(session: Session, doctor_id: str) -> dict[str, Any]:
    doctor = session.scalar(
        select(Doctor)
        .options(selectinload(Doctor.department), selectinload(Doctor.services))
        .where(Doctor.id == doctor_id)
    )
    if doctor is None:
        raise BackendError(404, "DOCTOR_NOT_FOUND", "The requested doctor was not found")

    now = datetime.now(timezone.utc)
    open_slots = list(
        session.scalars(
            select(TimeSlot)
            .where(
                TimeSlot.doctor_id == doctor.id,
                TimeSlot.is_available.is_(True),
                TimeSlot.booked_count < TimeSlot.capacity,
                TimeSlot.starts_at > now,
            )
            .order_by(TimeSlot.starts_at)
            .limit(20)
        ).all()
    )
    data = serialize_doctor(doctor).model_dump()
    data["upcoming_open_slots_count"] = len(open_slots)
    data["earliest_available_at"] = open_slots[0].starts_at.isoformat() if open_slots else None
    return data


def list_faqs(session: Session, *, include_inactive: bool = False) -> list[FAQ]:
    stmt = select(FAQ).order_by(FAQ.display_order, FAQ.question)
    if not include_inactive:
        stmt = stmt.where(FAQ.is_active.is_(True))
    return list(session.scalars(stmt).all())

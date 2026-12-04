"""Role-gated Staff/Administrator management endpoints for Care Plus."""

from __future__ import annotations

from datetime import date, datetime, time as time_type, timedelta, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from database.models import (
    Appointment,
    AppointmentReminder,
    AuditLog,
    ClinicProfile,
    Department,
    Doctor,
    FAQ,
    HandoffRequest,
    KnowledgeDocument,
    Service,
    TimeSlot,
    User,
)

from ..config import get_settings
from ..dependencies import get_database_session, require_staff_or_admin
from ..errors import BackendError
from ..schemas import (
    AppointmentRead,
    AuditLogRead,
    ClinicProfileRead,
    ClinicProfileUpdate,
    DepartmentCreate,
    DepartmentRead,
    DoctorCreate,
    DoctorRead,
    DoctorUpdate,
    Envelope,
    FAQCreate,
    FAQRead,
    HandoffRead,
    HandoffUpdate,
    KnowledgeDocumentCreate,
    KnowledgeDocumentRead,
    ReminderRead,
    ServiceCreate,
    ServiceRead,
    TimeSlotGenerateRequest,
    UserRead,
)
from ..services.booking import cancel_appointment
from ..services.clinic_service import serialize_doctor
from ..services.reminders import process_due_reminders
from ..services.retention import purge_expired_conversations, record_audit

router = APIRouter(prefix="/admin", tags=["admin"])


def _parse_hhmm(raw: str) -> time_type:
    return datetime.strptime(raw.strip(), "%H:%M").time()


def _parse_tz_offset(raw: str) -> timezone:
    dt = datetime.fromisoformat(f"2000-01-01T00:00:00{raw.strip()}")
    if dt.tzinfo is None:
        raise BackendError(422, "INVALID_TIMEZONE", "timezone_offset must be valid ISO 8601 offset")
    return dt.tzinfo  # type: ignore[return-value]


@router.get("/doctors", response_model=Envelope[list[DoctorRead]])
def admin_list_doctors(
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    docs = list(
        session.scalars(
            select(Doctor)
            .options(joinedload(Doctor.department), joinedload(Doctor.services))
            .order_by(Doctor.full_name.asc())
        ).unique().all()
    )
    return {
        "success": True,
        "message": "All doctors retrieved",
        "data": [serialize_doctor(doc) for doc in docs],
    }


@router.post("/doctors", response_model=Envelope[DoctorRead], status_code=status.HTTP_201_CREATED)
def admin_create_doctor(
    payload: DoctorCreate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        doctor = Doctor(
            full_name=payload.full_name,
            profile_image_url=payload.profile_image_url,
            qualification=payload.qualification,
            specialization=payload.specialization,
            experience_years=payload.experience_years,
            department_id=str(payload.department_id) if payload.department_id else None,
            available_days=payload.available_days,
            start_time=payload.start_time,
            end_time=payload.end_time,
            break_start=payload.break_start,
            break_end=payload.break_end,
            appointment_duration_minutes=payload.appointment_duration_minutes,
            consultation_fee_cents=payload.consultation_fee_cents,
            availability_status=payload.availability_status,
            bio=payload.bio,
            is_active=payload.is_active,
        )
        if payload.service_ids:
            services = list(
                session.scalars(select(Service).where(Service.id.in_([str(s) for s in payload.service_ids]))).all()
            )
            doctor.services = services
        session.add(doctor)
        session.flush()
        record_audit(
            session,
            action="doctor_created",
            resource_type="doctor",
            resource_id=doctor.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Created doctor profile {doctor.full_name}.",
        )
        session.refresh(doctor)
        result = serialize_doctor(doctor)
    return {"success": True, "message": "Doctor created", "data": result}


@router.put("/doctors/{doctor_id}", response_model=Envelope[DoctorRead])
def admin_update_doctor(
    doctor_id: UUID,
    payload: DoctorUpdate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        doctor = session.get(Doctor, str(doctor_id))
        if doctor is None:
            raise BackendError(404, "DOCTOR_NOT_FOUND", "Doctor profile was not found")
        updates = payload.model_dump(exclude_unset=True)
        service_ids = updates.pop("service_ids", None)
        if "department_id" in updates and updates["department_id"] is not None:
            updates["department_id"] = str(updates["department_id"])
        for key, value in updates.items():
            setattr(doctor, key, value)
        if service_ids is not None:
            doctor.services = list(
                session.scalars(select(Service).where(Service.id.in_([str(s) for s in service_ids]))).all()
            )
        session.flush()
        record_audit(
            session,
            action="doctor_updated",
            resource_type="doctor",
            resource_id=doctor.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Updated doctor profile {doctor.full_name}.",
        )
        session.refresh(doctor)
        result = serialize_doctor(doctor)
    return {"success": True, "message": "Doctor updated", "data": result}


@router.delete("/doctors/{doctor_id}", response_model=Envelope[DoctorRead])
def admin_deactivate_doctor(
    doctor_id: UUID,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        doctor = session.get(Doctor, str(doctor_id))
        if doctor is None:
            raise BackendError(404, "DOCTOR_NOT_FOUND", "Doctor profile was not found")
        doctor.is_active = False
        doctor.availability_status = "unavailable"
        session.flush()
        record_audit(
            session,
            action="doctor_deactivated",
            resource_type="doctor",
            resource_id=doctor.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Deactivated doctor profile {doctor.full_name}.",
        )
        result = serialize_doctor(doctor)
    return {"success": True, "message": "Doctor deactivated", "data": result}


@router.post("/departments", response_model=Envelope[DepartmentRead], status_code=status.HTTP_201_CREATED)
def admin_create_department(
    payload: DepartmentCreate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        dept = Department(**payload.model_dump())
        session.add(dept)
        session.flush()
        record_audit(
            session,
            action="department_created",
            resource_type="department",
            resource_id=dept.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Created department {dept.name}.",
        )
        result = DepartmentRead.model_validate(dept)
    return {"success": True, "message": "Department created", "data": result}


@router.post("/services", response_model=Envelope[ServiceRead], status_code=status.HTTP_201_CREATED)
def admin_create_service(
    payload: ServiceCreate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        service = Service(
            name=payload.name,
            department_id=str(payload.department_id) if payload.department_id else None,
            description=payload.description,
            duration_minutes=payload.duration_minutes,
            price_cents=payload.price_cents,
            is_active=payload.is_active,
        )
        session.add(service)
        session.flush()
        record_audit(
            session,
            action="service_created",
            resource_type="service",
            resource_id=service.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Created consultation service {service.name}.",
        )
        result = ServiceRead.model_validate(service)
    return {"success": True, "message": "Service created", "data": result}


@router.post("/time-slots/generate", response_model=Envelope[dict[str, int]])
def admin_generate_slots(
    payload: TimeSlotGenerateRequest,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        service = session.get(Service, str(payload.service_id))
        doctor = session.get(Doctor, str(payload.doctor_id))
        if service is None:
            raise BackendError(404, "SERVICE_NOT_FOUND", "Service not found")
        if doctor is None:
            raise BackendError(404, "DOCTOR_NOT_FOUND", "Doctor not found")

        tz = _parse_tz_offset(payload.timezone_offset)
        start_day = date.fromisoformat(payload.start_date)
        shift_start = _parse_hhmm(doctor.start_time)
        shift_end = _parse_hhmm(doctor.end_time)
        break_start = _parse_hhmm(doctor.break_start) if doctor.break_start else None
        break_end = _parse_hhmm(doctor.break_end) if doctor.break_end else None
        step = timedelta(minutes=doctor.appointment_duration_minutes)

        created_count = 0
        for offset in range(payload.days):
            day = start_day + timedelta(days=offset)
            day_name = day.strftime("%A")
            if doctor.available_days and day_name not in doctor.available_days:
                continue

            cursor = datetime.combine(day, shift_start, tzinfo=tz)
            day_end = datetime.combine(day, shift_end, tzinfo=tz)
            brk_s = datetime.combine(day, break_start, tzinfo=tz) if break_start else None
            brk_e = datetime.combine(day, break_end, tzinfo=tz) if break_end else None

            while cursor + step <= day_end:
                slot_end = cursor + step
                in_break = bool(brk_s and brk_e and cursor < brk_e and slot_end > brk_s)
                if not in_break:
                    starts_utc = cursor.astimezone(timezone.utc)
                    ends_utc = slot_end.astimezone(timezone.utc)
                    exists = session.scalar(
                        select(TimeSlot).where(
                            TimeSlot.service_id == service.id,
                            TimeSlot.doctor_id == doctor.id,
                            TimeSlot.starts_at == starts_utc,
                        )
                    )
                    if exists is None:
                        session.add(
                            TimeSlot(
                                service_id=service.id,
                                doctor_id=doctor.id,
                                starts_at=starts_utc,
                                ends_at=ends_utc,
                                capacity=payload.capacity,
                                is_available=True,
                            )
                        )
                        created_count += 1
                cursor = slot_end

        record_audit(
            session,
            action="slots_generated",
            resource_type="time_slot",
            resource_id=doctor.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Generated {created_count} schedule slots for {doctor.full_name}.",
        )
    return {
        "success": True,
        "message": f"Generated {created_count} schedule slots",
        "data": {"created": created_count},
    }


@router.get("/appointments", response_model=Envelope[list[AppointmentRead]])
def admin_list_appointments(
    status_filter: str | None = Query(default=None, alias="status"),
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    stmt = (
        select(Appointment)
        .options(
            joinedload(Appointment.time_slot),
            joinedload(Appointment.service),
            joinedload(Appointment.doctor),
        )
        .order_by(Appointment.created_at.desc())
    )
    if status_filter:
        stmt = stmt.where(Appointment.status == status_filter)
    rows = list(session.scalars(stmt).all())
    return {
        "success": True,
        "message": "Clinic appointments retrieved",
        "data": [AppointmentRead.model_validate(item) for item in rows],
    }


@router.post("/appointments/{appointment_id}/cancel", response_model=Envelope[AppointmentRead])
def admin_cancel_appointment(
    appointment_id: UUID,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        appointment, _ = cancel_appointment(session, appointment_id)
        record_audit(
            session,
            action="admin_appointment_cancelled",
            resource_type="appointment",
            resource_id=appointment.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Staff cancelled appointment {appointment.id}.",
        )
        result = AppointmentRead.model_validate(appointment)
    return {"success": True, "message": "Appointment cancelled by staff", "data": result}


@router.get("/patients", response_model=Envelope[list[UserRead]])
def admin_list_patients(
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    rows = list(
        session.scalars(
            select(User).where(User.role == "patient").order_by(User.created_at.desc())
        ).all()
    )
    return {
        "success": True,
        "message": "Patients retrieved",
        "data": [UserRead.model_validate(u) for u in rows],
    }


@router.put("/clinic", response_model=Envelope[ClinicProfileRead])
def admin_update_clinic_profile(
    payload: ClinicProfileUpdate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        profile = session.scalar(select(ClinicProfile).limit(1))
        if profile is None:
            profile = ClinicProfile(name="Care Plus")
            session.add(profile)
            session.flush()
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(profile, key, value)
        session.flush()
        record_audit(
            session,
            action="clinic_profile_updated",
            resource_type="clinic_profile",
            resource_id=profile.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary="Updated Care Plus clinic profile.",
        )
        result = ClinicProfileRead.model_validate(profile)
    return {"success": True, "message": "Clinic profile updated", "data": result}


@router.get("/knowledge", response_model=Envelope[list[KnowledgeDocumentRead]])
def admin_list_knowledge(
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    docs = list(session.scalars(select(KnowledgeDocument).order_by(KnowledgeDocument.title.asc())).all())
    return {
        "success": True,
        "message": "Knowledge documents retrieved",
        "data": [KnowledgeDocumentRead.model_validate(d) for d in docs],
    }


@router.post("/knowledge", response_model=Envelope[KnowledgeDocumentRead], status_code=status.HTTP_201_CREATED)
def admin_create_knowledge(
    payload: KnowledgeDocumentCreate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        doc = KnowledgeDocument(**payload.model_dump())
        session.add(doc)
        session.flush()
        record_audit(
            session,
            action="knowledge_created",
            resource_type="knowledge_document",
            resource_id=doc.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Created knowledge document {doc.source_key}.",
        )
        result = KnowledgeDocumentRead.model_validate(doc)
    return {"success": True, "message": "Knowledge document created", "data": result}


@router.put("/knowledge/{doc_id}", response_model=Envelope[KnowledgeDocumentRead])
def admin_update_knowledge(
    doc_id: UUID,
    payload: KnowledgeDocumentCreate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        doc = session.get(KnowledgeDocument, str(doc_id))
        if doc is None:
            raise BackendError(404, "DOCUMENT_NOT_FOUND", "Knowledge document not found")
        for key, value in payload.model_dump().items():
            setattr(doc, key, value)
        session.flush()
        record_audit(
            session,
            action="knowledge_updated",
            resource_type="knowledge_document",
            resource_id=doc.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Updated knowledge document {doc.source_key}.",
        )
        result = KnowledgeDocumentRead.model_validate(doc)
    return {"success": True, "message": "Knowledge document updated", "data": result}


@router.delete("/knowledge/{doc_id}", response_model=Envelope[dict[str, str]])
def admin_delete_knowledge(
    doc_id: UUID,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        doc = session.get(KnowledgeDocument, str(doc_id))
        if doc is None:
            raise BackendError(404, "DOCUMENT_NOT_FOUND", "Knowledge document not found")
        source_key = doc.source_key
        session.delete(doc)
        record_audit(
            session,
            action="knowledge_deleted",
            resource_type="knowledge_document",
            resource_id=str(doc_id),
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Deleted knowledge document {source_key}.",
        )
    return {"success": True, "message": "Knowledge document deleted", "data": {"deleted": str(doc_id)}}


@router.get("/faqs", response_model=Envelope[list[FAQRead]])
def admin_list_faqs(
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    rows = list(session.scalars(select(FAQ).order_by(FAQ.display_order.asc())).all())
    return {
        "success": True,
        "message": "FAQs retrieved",
        "data": [FAQRead.model_validate(item) for item in rows],
    }


@router.post("/faqs", response_model=Envelope[FAQRead], status_code=status.HTTP_201_CREATED)
def admin_create_faq(
    payload: FAQCreate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        faq = FAQ(**payload.model_dump())
        session.add(faq)
        session.flush()
        record_audit(
            session,
            action="faq_created",
            resource_type="faq",
            resource_id=faq.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Created FAQ ({faq.category}).",
        )
        result = FAQRead.model_validate(faq)
    return {"success": True, "message": "FAQ created", "data": result}


@router.delete("/faqs/{faq_id}", response_model=Envelope[dict[str, str]])
def admin_delete_faq(
    faq_id: UUID,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        faq = session.get(FAQ, str(faq_id))
        if faq is None:
            raise BackendError(404, "FAQ_NOT_FOUND", "FAQ entry not found")
        session.delete(faq)
        record_audit(
            session,
            action="faq_deleted",
            resource_type="faq",
            resource_id=str(faq_id),
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary="Deleted FAQ entry.",
        )
    return {"success": True, "message": "FAQ deleted", "data": {"deleted": str(faq_id)}}


@router.get("/handoffs", response_model=Envelope[list[HandoffRead]])
def admin_list_handoffs(
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    rows = list(session.scalars(select(HandoffRequest).order_by(HandoffRequest.created_at.desc())).all())
    return {
        "success": True,
        "message": "Handoff requests retrieved",
        "data": [HandoffRead.model_validate(h) for h in rows],
    }


@router.put("/handoffs/{handoff_id}", response_model=Envelope[HandoffRead])
def admin_update_handoff(
    handoff_id: UUID,
    payload: HandoffUpdate,
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        handoff = session.get(HandoffRequest, str(handoff_id))
        if handoff is None:
            raise BackendError(404, "HANDOFF_NOT_FOUND", "Handoff request not found")
        handoff.status = payload.status
        handoff.staff_notes = payload.staff_notes
        session.flush()
        record_audit(
            session,
            action="handoff_updated",
            resource_type="handoff_request",
            resource_id=handoff.id,
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Marked handoff {handoff.status}.",
        )
        result = HandoffRead.model_validate(handoff)
    return {"success": True, "message": "Handoff updated", "data": result}


@router.get("/reminders", response_model=Envelope[list[ReminderRead]])
def admin_list_reminders(
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    rows = list(session.scalars(select(AppointmentReminder).order_by(AppointmentReminder.remind_at.asc())).all())
    return {
        "success": True,
        "message": "Clinic reminders retrieved",
        "data": [ReminderRead.model_validate(r) for r in rows],
    }


@router.post("/reminders/process", response_model=Envelope[dict[str, int]])
def admin_process_reminders(
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    with session.begin():
        counts = process_due_reminders(session)
        record_audit(
            session,
            action="reminders_processed",
            resource_type="appointment_reminder",
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Processed due reminders: {counts}.",
        )
    return {"success": True, "message": "Reminders processed", "data": counts}


@router.get("/audit-logs", response_model=Envelope[list[AuditLogRead]])
def admin_list_audit_logs(
    limit: int = Query(default=100, ge=1, le=500),
    _: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    rows = list(session.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)).all())
    return {
        "success": True,
        "message": "Audit logs retrieved",
        "data": [AuditLogRead.model_validate(row) for row in rows],
    }


@router.post("/retention/purge", response_model=Envelope[dict[str, int]])
def admin_purge_retention(
    retention_days: int | None = Query(default=None, ge=1, le=3650),
    actor: User = Depends(require_staff_or_admin),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    days = retention_days or get_settings().conversation_retention_days
    with session.begin():
        counts = purge_expired_conversations(session, retention_days=days)
        record_audit(
            session,
            action="admin_retention_purge",
            resource_type="conversation",
            actor_user_id=actor.id,
            actor_role=actor.role,
            summary=f"Manual retention purge ({days}d): {counts}.",
        )
    return {"success": True, "message": "Retention purge completed", "data": counts}

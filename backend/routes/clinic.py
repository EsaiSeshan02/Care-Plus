"""Public clinic directory, doctor schedules, FAQs, and knowledge-search endpoints."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..dependencies import get_database_session
from ..schemas import ClinicProfileRead, DepartmentRead, DoctorRead, Envelope, FAQRead
from ..services.clinic_service import (
    get_clinic_profile,
    get_doctor_detail,
    list_departments,
    list_doctors,
    list_faqs,
    serialize_doctor,
)
from ..services.knowledge_service import search_clinic_knowledge

router = APIRouter(tags=["clinic"])


@router.get("/clinic", response_model=Envelope[ClinicProfileRead | None])
def read_clinic_profile(session: Session = Depends(get_database_session)) -> dict[str, Any]:
    profile = get_clinic_profile(session)
    return {
        "success": True,
        "message": "Clinic profile retrieved",
        "data": ClinicProfileRead.model_validate(profile) if profile else None,
    }


@router.get("/departments", response_model=Envelope[list[DepartmentRead]])
def read_departments(session: Session = Depends(get_database_session)) -> dict[str, Any]:
    departments = list_departments(session)
    return {
        "success": True,
        "message": "Departments retrieved",
        "data": [DepartmentRead.model_validate(dept) for dept in departments],
    }


@router.get("/doctors", response_model=Envelope[list[DoctorRead]])
def read_doctors(
    department_id: UUID | None = Query(default=None),
    specialization: str | None = Query(default=None),
    available_day: str | None = Query(default=None),
    service_id: UUID | None = Query(default=None),
    q: str | None = Query(default=None),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    doctors = list_doctors(
        session,
        department_id=str(department_id) if department_id else None,
        specialization=specialization,
        available_day=available_day,
        service_id=str(service_id) if service_id else None,
        query=q,
    )
    return {
        "success": True,
        "message": "Doctors retrieved",
        "data": [serialize_doctor(doc) for doc in doctors],
    }


@router.get("/doctors/{doctor_id}", response_model=Envelope[dict[str, Any]])
def read_doctor(
    doctor_id: UUID,
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    detail = get_doctor_detail(session, str(doctor_id))
    return {
        "success": True,
        "message": "Doctor details retrieved",
        "data": detail,
    }


@router.get("/faqs", response_model=Envelope[list[FAQRead]])
def read_faqs(session: Session = Depends(get_database_session)) -> dict[str, Any]:
    faqs = list_faqs(session)
    return {
        "success": True,
        "message": "FAQs retrieved",
        "data": [FAQRead.model_validate(faq) for faq in faqs],
    }


@router.get("/knowledge/search", response_model=Envelope[list[dict[str, Any]]])
def search_knowledge(
    q: str = Query(min_length=1, max_length=300),
    limit: int = Query(default=3, ge=1, le=10),
    session: Session = Depends(get_database_session),
) -> dict[str, Any]:
    results = search_clinic_knowledge(session, q, limit=limit)
    return {
        "success": True,
        "message": "Knowledge search completed",
        "data": results,
    }

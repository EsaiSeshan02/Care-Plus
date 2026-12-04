"""Opt-in local-development seeder for Care Plus clinic directory, doctors, slots, and KB."""

from __future__ import annotations

import argparse
import os
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from sqlalchemy import inspect, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from database.config import SessionLocal, engine
from database.models import (
    FAQ,
    ClinicProfile,
    Department,
    Doctor,
    KnowledgeDocument,
    Service,
    TimeSlot,
)

DEMO_DATABASE_URL = "sqlite:///./care_plus.db"


class ClinicSeedSafetyError(RuntimeError):
    """Raised when the target database is not safe for local clinic seeding."""


def _validate_target(
    database_url: str | None,
    environment: str | None,
    active_engine: Engine,
    repository_root: Path,
) -> None:
    if environment != "development":
        raise ClinicSeedSafetyError("Set CARE_PLUS_ENV=development before seeding clinic data.")
    if database_url != DEMO_DATABASE_URL:
        raise ClinicSeedSafetyError(f"Set DATABASE_URL to {DEMO_DATABASE_URL} for local clinic seeding.")
    if active_engine.dialect.name != "sqlite":
        raise ClinicSeedSafetyError("The clinic seeder only supports the local SQLite database.")

    expected_path = (repository_root / "care_plus.db").resolve()
    configured_path = Path(active_engine.url.database or "").resolve()
    if configured_path != expected_path:
        raise ClinicSeedSafetyError("The clinic seeder only permits the repository's care_plus.db.")
    if not expected_path.is_file():
        raise ClinicSeedSafetyError("Database file is missing; apply the Alembic migration first.")

    required_tables = {
        "clinic_profiles",
        "departments",
        "doctors",
        "doctor_services",
        "faqs",
        "knowledge_documents",
        "services",
        "time_slots",
    }
    missing = required_tables.difference(inspect(active_engine).get_table_names())
    if missing:
        raise ClinicSeedSafetyError("Database schema is incomplete; run Alembic upgrade head first.")


def seed_clinic_data(session: Session, *, now: datetime | None = None) -> dict[str, int]:
    """Idempotently populate editable local-development Care Plus clinic catalog records."""

    created_counts = {"departments": 0, "services": 0, "doctors": 0, "slots": 0, "docs": 0, "faqs": 0}

    if session.scalar(select(ClinicProfile.id).limit(1)) is None:
        session.add(
            ClinicProfile(
                name="Care Plus",
                introduction=(
                    "Care Plus is a multi-specialty outpatient clinic providing primary care, "
                    "cardiology, dermatology, pediatrics, and orthopedics with an accessible digital reception desk."
                ),
                history="[Editable Clinic History — Update in Care Plus Staff Admin]",
                mission=(
                    "Deliver attentive, timely, and transparent outpatient care where every patient "
                    "is supported from scheduling through follow-up."
                ),
                vision="Combine trusted medical specialists with reliable digital reception access.",
                philosophy="Clear communication, respectful care for elderly patients, and punctual scheduling.",
                address="[Editable Clinic Address — Configure in Staff Admin]",
                phone="[Editable Reception Phone — +1 (555) 010-2000]",
                emergency_phone="[Editable Emergency Helpline — Call local 911 / Emergency Desk]",
                email="reception@careplus.example",
                opening_hours="Monday to Saturday, 08:00 AM – 08:00 PM",
                weekly_holidays="Sunday (Emergency desk guidance only)",
                timezone_offset="+00:00",
                facilities=[
                    {
                        "title": "Outpatient Consultation Suites",
                        "description": "Private, accessible consultation rooms across all departments.",
                    },
                    {
                        "title": "Diagnostic & Sample Collection",
                        "description": "On-site blood draw and diagnostic test preparation support.",
                    },
                    {
                        "title": "Senior & Caregiver Lounge",
                        "description": "Wheelchair-accessible reception area with priority assistance.",
                    },
                ],
                appointment_procedure=(
                    "Choose a department or doctor, pick an open slot, and confirm your booking online "
                    "or through the Care Plus Virtual Receptionist."
                ),
                appointment_policy="Please arrive 15 minutes prior to your appointment with a valid photo ID.",
                cancellation_policy="Appointments may be cancelled or rescheduled at least 2 hours before the slot.",
                rescheduling_policy="Rescheduling moves your booking to a verified open slot for the same service.",
                registration_requirements="Full name, contact phone or email, and any relevant medical notes.",
                payment_info="[Editable Payment & Insurance Policy — Configure in Staff Admin]",
            )
        )

    dept_specs = [
        ("General Medicine", "general-medicine", "Primary care, preventive health checks, and chronic care.", "Ground Floor"),
        ("Cardiology", "cardiology", "Heart health evaluations, ECG follow-ups, and blood pressure management.", "2nd Floor"),
        ("Dermatology", "dermatology", "Skin, hair, and nail consultations and outpatient procedures.", "1st Floor"),
        ("Pediatrics", "pediatrics", "Child wellness checkups, immunizations, and pediatric care.", "1st Floor"),
    ]
    dept_map: dict[str, Department] = {}
    for name, slug, desc, floor in dept_specs:
        dept = session.scalar(select(Department).where(Department.slug == slug))
        if dept is None:
            dept = Department(name=name, slug=slug, description=desc, floor_location=floor, is_active=True)
            session.add(dept)
            session.flush()
            created_counts["departments"] += 1
        dept_map[slug] = dept

    svc_specs = [
        ("General Consultation", "general-medicine", "Comprehensive primary care consultation.", 30, 5000),
        ("Cardiology Consultation", "cardiology", "Specialist heart and cardiovascular evaluation.", 30, 12000),
        ("Dermatology Consultation", "dermatology", "Specialist skin and dermatologic assessment.", 30, 9500),
        ("Pediatric Consultation", "pediatrics", "Child health and developmental consultation.", 30, 8000),
    ]
    svc_map: dict[str, Service] = {}
    for name, dept_slug, desc, dur, price in svc_specs:
        svc = session.scalar(select(Service).where(Service.name == name))
        if svc is None:
            svc = Service(
                name=name,
                department_id=dept_map[dept_slug].id,
                description=desc,
                duration_minutes=dur,
                price_cents=price,
                is_active=True,
            )
            session.add(svc)
            session.flush()
            created_counts["services"] += 1
        svc_map[name] = svc

    doc_specs = [
        (
            "Dr. Sarah Jenkins",
            "MBBS, MD (Internal Medicine)",
            "General Medicine",
            11,
            "general-medicine",
            "General Consultation",
            ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "09:00",
            "17:00",
            "13:00",
            "14:00",
            5000,
        ),
        (
            "Dr. Arjun Mehta",
            "MD, DM (Cardiology)",
            "Cardiology",
            14,
            "cardiology",
            "Cardiology Consultation",
            ["Monday", "Wednesday", "Friday", "Saturday"],
            "10:00",
            "19:00",
            "14:00",
            "15:00",
            12000,
        ),
        (
            "Dr. Maya Patel",
            "MD (Dermatology)",
            "Dermatology",
            9,
            "dermatology",
            "Dermatology Consultation",
            ["Tuesday", "Thursday", "Friday", "Saturday"],
            "11:00",
            "20:00",
            "14:30",
            "15:30",
            9500,
        ),
        (
            "Dr. Daniel Brooks",
            "MD (Pediatrics)",
            "Pediatrics",
            10,
            "pediatrics",
            "Pediatric Consultation",
            ["Monday", "Tuesday", "Thursday", "Friday"],
            "08:30",
            "16:30",
            "12:30",
            "13:30",
            8000,
        ),
    ]
    doctors: list[tuple[Doctor, Service]] = []
    for (
        full_name,
        qual,
        spec,
        exp,
        dept_slug,
        svc_name,
        days,
        start_t,
        end_t,
        brk_s,
        brk_e,
        fee,
    ) in doc_specs:
        doc = session.scalar(select(Doctor).where(Doctor.full_name == full_name))
        svc = svc_map[svc_name]
        if doc is None:
            doc = Doctor(
                full_name=full_name,
                qualification=qual,
                specialization=spec,
                experience_years=exp,
                department_id=dept_map[dept_slug].id,
                available_days=days,
                start_time=start_t,
                end_time=end_t,
                break_start=brk_s,
                break_end=brk_e,
                appointment_duration_minutes=30,
                consultation_fee_cents=fee,
                availability_status="available",
                is_active=True,
            )
            doc.services.append(svc)
            session.add(doc)
            session.flush()
            created_counts["doctors"] += 1
        doctors.append((doc, svc))

    current_time = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    first_day = current_time.date() + timedelta(days=1)
    slot_hours = (9, 11, 15, 17, 18)
    for doc, svc in doctors:
        for offset in range(7):
            slot_date: date = first_day + timedelta(days=offset)
            weekday = slot_date.strftime("%A")
            if weekday not in doc.available_days:
                continue
            for hour in slot_hours:
                start_dt = datetime.combine(slot_date, time(hour=hour), tzinfo=timezone.utc)
                existing_slot = session.scalar(
                    select(TimeSlot).where(
                        TimeSlot.service_id == svc.id,
                        TimeSlot.doctor_id == doc.id,
                        TimeSlot.starts_at == start_dt,
                    )
                )
                if existing_slot is None:
                    session.add(
                        TimeSlot(
                            service_id=svc.id,
                            doctor_id=doc.id,
                            starts_at=start_dt,
                            ends_at=start_dt + timedelta(minutes=30),
                            capacity=1,
                            booked_count=0,
                            is_available=True,
                        )
                    )
                    created_counts["slots"] += 1

    kb_specs = [
        (
            "Clinic Hours & Emergency Guidance",
            "operations",
            "clinic-hours-and-emergency.md",
            (
                "Care Plus is open Monday through Saturday from 08:00 AM to 08:00 PM and is closed on Sundays "
                "for routine outpatient consultations. For chest pain, severe breathing difficulty, or medical "
                "emergencies, contact emergency services immediately rather than waiting for an outpatient slot."
            ),
        ),
        (
            "Appointment, Rescheduling & Cancellation Policy",
            "policies",
            "appointment-policies.md",
            (
                "Patients should arrive 15 minutes before their consultation with a valid photo ID and any "
                "prior test reports. Appointments may be rescheduled or cancelled through the Care Plus portal "
                "or Virtual Receptionist, which releases the slot immediately for other patients."
            ),
        ),
        (
            "Preparation for Lab & Fasting Panels",
            "guidance",
            "lab-preparation-guide.md",
            (
                "For standard fasting blood glucose or lipid panels, avoid food and drinks other than plain water "
                "for 8 to 12 hours prior to your morning appointment unless your doctor instructed otherwise."
            ),
        ),
    ]
    for title, category, source_key, content in kb_specs:
        if session.scalar(select(KnowledgeDocument).where(KnowledgeDocument.source_key == source_key)) is None:
            session.add(
                KnowledgeDocument(
                    title=title,
                    category=category,
                    source_key=source_key,
                    content=content,
                    is_approved=True,
                    is_active=True,
                )
            )
            created_counts["docs"] += 1

    faq_specs = [
        (
            "What are Care Plus opening hours?",
            "Care Plus is open Monday to Saturday from 08:00 AM to 08:00 PM. Routine clinics are closed on Sundays.",
            "hours",
            1,
        ),
        (
            "How do I book, reschedule, or cancel an appointment?",
            "You can book, reschedule, or cancel directly in the Appointments section or by chatting with the Care Plus Virtual Receptionist.",
            "appointments",
            2,
        ),
        (
            "What should I bring to my first clinic visit?",
            "Please bring a valid photo ID, any current medication list, and previous test or specialist reports.",
            "visits",
            3,
        ),
        (
            "What if a doctor is on duty but no slots are shown?",
            "A doctor's working hours indicate when they practice, while appointment slots reflect unbooked openings. Try another date or ask the receptionist for the earliest free slot.",
            "scheduling",
            4,
        ),
    ]
    for q, a, cat, order in faq_specs:
        if session.scalar(select(FAQ).where(FAQ.question == q)) is None:
            session.add(FAQ(question=q, answer=a, category=cat, display_order=order, is_active=True))
            created_counts["faqs"] += 1

    session.flush()
    return created_counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seed local-development Care Plus clinic catalog data.")
    parser.add_argument("--apply", action="store_true", help="Write local clinic catalog records.")
    args = parser.parse_args(argv)
    if not args.apply:
        print("No changes made. Add --apply to seed local clinic catalog data.")
        return 0

    repository_root = Path(__file__).resolve().parents[1]
    try:
        _validate_target(os.getenv("DATABASE_URL"), os.getenv("CARE_PLUS_ENV"), engine, repository_root)
        with SessionLocal.begin() as session:
            counts = seed_clinic_data(session)
    except ClinicSeedSafetyError as exc:
        parser.error(str(exc))

    print(f"Seeded Care Plus local clinic catalog: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

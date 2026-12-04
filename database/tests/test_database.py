from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.config import (
    DatabaseConnectionError,
    initialize_database,
    session_scope,
    verify_database_connection,
)
from database.models import (
<<<<<<< HEAD
    FAQ,
    Appointment,
    AppointmentReminder,
    AuditLog,
    Base,
    ClinicProfile,
    Conversation,
    Department,
    Doctor,
    DoctorService,
    HandoffRequest,
    KnowledgeDocument,
=======
    Appointment,
    Base,
    Conversation,
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    Service,
    TimeSlot,
    ToolExecutionLog,
    User,
)


@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    initialize_database(engine, create_tables=True)
    yield engine
    engine.dispose()


@pytest.fixture
def session_factory(test_engine):
    return sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


def create_appointment_records(session):
    user = User(full_name="Jordan Lee", email="jordan@example.test")
    service = Service(name="General consultation", duration_minutes=30)
    session.add_all([user, service])
    session.flush()
    slot = TimeSlot(
        service_id=service.id,
        starts_at=datetime(2026, 12, 4, 9, tzinfo=timezone.utc),
        ends_at=datetime(2026, 12, 4, 9, 30, tzinfo=timezone.utc),
    )
    session.add(slot)
    session.flush()
    appointment = Appointment(
        user_id=user.id,
        service_id=service.id,
        time_slot_id=slot.id,
        patient_name="Jordan Lee",
        idempotency_key="book-session-1",
    )
    session.add(appointment)
    return user, service, slot, appointment


def test_initialization_and_database_connection(test_engine):
    verify_database_connection(test_engine)
    assert set(Base.metadata.tables) == {
        "users",
<<<<<<< HEAD
        "departments",
        "doctors",
        "doctor_services",
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        "services",
        "time_slots",
        "appointments",
        "conversations",
        "tool_execution_logs",
<<<<<<< HEAD
        "clinic_profiles",
        "knowledge_documents",
        "faqs",
        "appointment_reminders",
        "handoff_requests",
        "audit_logs",
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    }


def test_session_scope_commits_and_closes(session_factory):
    with session_scope(session_factory) as session:
        session.add(User(full_name="Sam Example"))

    with session_factory() as session:
        assert session.scalar(select(User.full_name)) == "Sam Example"


def test_session_scope_rolls_back_on_error(session_factory):
    with pytest.raises(RuntimeError, match="abort transaction"):
        with session_scope(session_factory) as session:
            session.add(User(full_name="Not saved"))
            raise RuntimeError("abort transaction")

    with session_factory() as session:
        assert session.scalar(select(User.id)) is None


def test_relationships_and_constraints(session_factory):
    with session_scope(session_factory) as session:
        user, service, slot, appointment = create_appointment_records(session)
        session.flush()
        assert appointment.user is user
        assert appointment.service is service
        assert appointment.time_slot is slot
        assert user.appointments == [appointment]

    with pytest.raises(IntegrityError):
        with session_scope(session_factory) as session:
            session.add(Service(name="Bad duration", duration_minutes=0))
            session.flush()


def test_unique_constraints_prevent_duplicate_email_and_idempotency(session_factory):
    with session_scope(session_factory) as session:
        session.add(User(full_name="First", email="same@example.test"))

    with pytest.raises(IntegrityError):
        with session_scope(session_factory) as session:
            session.add(User(full_name="Second", email="same@example.test"))
            session.flush()

    with session_scope(session_factory) as session:
        create_appointment_records(session)

    with pytest.raises(IntegrityError):
        with session_scope(session_factory) as session:
            user = User(full_name="Morgan Chen", email="morgan@example.test")
            service = Service(name="Follow-up consultation", duration_minutes=20)
            session.add_all([user, service])
            session.flush()
            slot = TimeSlot(
                service_id=service.id,
                starts_at=datetime(2026, 12, 5, 10, tzinfo=timezone.utc),
                ends_at=datetime(2026, 12, 5, 10, 20, tzinfo=timezone.utc),
            )
            session.add(slot)
            session.flush()
            session.add(
                Appointment(
                    user_id=user.id,
                    service_id=service.id,
                    time_slot_id=slot.id,
                    patient_name="Jordan Lee",
                    idempotency_key="book-session-1",
                )
            )
            session.flush()


def test_agent_conversation_fields_and_tool_envelope_are_persistable(session_factory):
    """The persistence fields keep the agent's string IDs and JSON envelopes."""

    with session_scope(session_factory) as session:
        conversation = Conversation(
            session_id="voice-session-123",
            user_id=None,
            role="user",
            content="I need a checkup",
            extra_data={"source": "voice"},
        )
        session.add(conversation)
        session.flush()
        log = ToolExecutionLog(
            session_id=conversation.session_id,
            conversation_id=conversation.id,
            tool_name="check_availability",
            parameters={"date": "2026-12-10"},
            result={"success": True, "message": "Available slots found", "data": {"slots": []}},
            success=True,
            duration_ms=25,
        )
        session.add(log)

    with session_factory() as session:
        stored = session.scalar(select(ToolExecutionLog))
        assert stored is not None
        assert stored.result == {
            "success": True,
            "message": "Available slots found",
            "data": {"slots": []},
        }
        assert stored.conversation.content == "I need a checkup"
        assert stored.conversation.extra_data == {"source": "voice"}


def test_invalid_status_and_time_window_are_rejected(session_factory):
    with pytest.raises(IntegrityError):
        with session_scope(session_factory) as session:
            user, service, slot, _ = create_appointment_records(session)
            session.flush()
            session.add(
                Appointment(
                    user_id=user.id,
                    service_id=service.id,
                    time_slot_id=slot.id,
                    patient_name="Jordan Lee",
                    status="booked-ish",
                )
            )
            session.flush()

    with pytest.raises(IntegrityError):
        with session_scope(session_factory) as session:
            service = Service(name="Other service", duration_minutes=20)
            session.add(service)
            session.flush()
            session.add(
                TimeSlot(
                    service_id=service.id,
                    starts_at=datetime.now(timezone.utc),
                    ends_at=datetime.now(timezone.utc) - timedelta(minutes=1),
                )
            )
            session.flush()


def test_connection_error_is_reported():
    broken_engine = create_engine("sqlite+pysqlite:///Z:/not-a-real-care-plus-dir/db.sqlite3")
    try:
        with pytest.raises(DatabaseConnectionError, match="Could not connect"):
            verify_database_connection(broken_engine)
    finally:
        broken_engine.dispose()
<<<<<<< HEAD


def test_clinic_doctors_kb_reminders_and_audit_models(session_factory):
    with session_scope(session_factory) as session:
        dept = Department(name="Cardiology", slug="cardiology", floor_location="2nd Floor")
        service = Service(name="Cardiology Consultation", duration_minutes=30, department=dept)
        doctor = Doctor(
            full_name="Dr. Sample Cardiologist",
            qualification="MD, FACC",
            specialization="Cardiology",
            experience_years=12,
            department=dept,
            available_days=["Monday", "Wednesday", "Friday"],
            start_time="09:00",
            end_time="17:00",
            break_start="13:00",
            break_end="14:00",
            appointment_duration_minutes=30,
            consultation_fee_cents=15000,
            availability_status="available",
        )
        doctor.services.append(service)
        profile = ClinicProfile(
            name="Care Plus",
            opening_hours="Mon-Sat 08:00-20:00",
            facilities=[{"title": "OPD Suites", "description": "Outpatient consultation rooms"}],
        )
        kb_doc = KnowledgeDocument(
            title="Appointment Policy",
            category="policy",
            source_key="clinic-appointment-policy.md",
            content="Arrive 15 minutes prior to your consultation.",
            is_approved=True,
        )
        faq = FAQ(
            question="What should I bring?",
            answer="Bring a valid photo ID and prior medical records.",
            category="visits",
        )
        user = User(full_name="Pat Test", email="pat@example.test", role="patient")
        session.add_all([dept, service, doctor, profile, kb_doc, faq, user])
        session.flush()

        slot = TimeSlot(
            service_id=service.id,
            doctor_id=doctor.id,
            starts_at=datetime(2026, 12, 10, 10, tzinfo=timezone.utc),
            ends_at=datetime(2026, 12, 10, 10, 30, tzinfo=timezone.utc),
        )
        session.add(slot)
        session.flush()

        appt = Appointment(
            user_id=user.id,
            service_id=service.id,
            doctor_id=doctor.id,
            time_slot_id=slot.id,
            patient_name="Pat Test",
        )
        session.add(appt)
        session.flush()

        reminder = AppointmentReminder(
            appointment_id=appt.id,
            user_id=user.id,
            remind_at=datetime(2026, 12, 9, 10, tzinfo=timezone.utc),
            offset_minutes=1440,
            channel="email",
            status="scheduled",
            provider_configured=False,
        )
        handoff = HandoffRequest(
            session_id="sess-1",
            user_id=user.id,
            patient_name="Pat Test",
            reason="Complex insurance question",
        )
        audit = AuditLog(
            actor_user_id=user.id,
            actor_role="patient",
            action="BOOK_APPOINTMENT",
            resource_type="appointment",
            resource_id=appt.id,
            summary="Booked Cardiology Consultation",
        )
        session.add_all([reminder, handoff, audit])

    with session_factory() as session:
        stored_doc = session.scalar(select(Doctor))
        assert stored_doc is not None
        assert stored_doc.department.name == "Cardiology"
        assert len(stored_doc.services) == 1
        assert session.scalar(select(AppointmentReminder)).status == "scheduled"
        assert session.scalar(select(HandoffRequest)).status == "open"
        assert session.scalar(select(AuditLog)).action == "BOOK_APPOINTMENT"
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

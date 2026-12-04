from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from ai_agent.models import ConversationRequest, Intent
from backend.services.agent_service import AgentService, DatabaseToolClient
from database.models import (
    Base,
    ClinicProfile,
    Department,
    Doctor,
    FAQ,
    HandoffRequest,
    KnowledgeDocument,
    Service,
    TimeSlot,
)


@pytest.fixture
def intelligent_agent():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_fk(connection, _):
        cur = connection.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).date()
    tomorrow_evening = datetime.combine(tomorrow, datetime.min.time(), tzinfo=timezone.utc).replace(hour=17, minute=30)

    with sessions.begin() as session:
        session.add(
            ClinicProfile(
                name="Care Plus Medical Center",
                opening_hours="Mon-Sat 08:00-20:00",
                weekly_holidays="Sunday",
                emergency_phone="+1-555-0199",
                timezone_offset="+00:00",
            )
        )
        dept_derm = Department(name="Dermatology", slug="dermatology", description="Skin and hair clinic")
        dept_card = Department(name="Cardiology", slug="cardiology", description="Heart clinic")
        session.add_all([dept_derm, dept_card])
        session.flush()

        svc_derm = Service(name="Dermatology Consultation", duration_minutes=30, department_id=dept_derm.id)
        svc_card = Service(name="Cardiology Consultation", duration_minutes=30, department_id=dept_card.id)
        session.add_all([svc_derm, svc_card])
        session.flush()

        doc_derm = Doctor(
            full_name="Dr. Priya Nair",
            qualification="MD Dermatology",
            specialization="Dermatology",
            department_id=dept_derm.id,
            available_days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            start_time="09:00",
            end_time="19:00",
            appointment_duration_minutes=30,
        )
        doc_derm.services.append(svc_derm)
        doc_card = Doctor(
            full_name="Dr. Arjun Mehta",
            qualification="MD Cardiology",
            specialization="Cardiology",
            department_id=dept_card.id,
            available_days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            start_time="08:30",
            end_time="17:00",
            appointment_duration_minutes=30,
        )
        doc_card.services.append(svc_card)
        session.add_all([doc_derm, doc_card])
        session.flush()

        session.add(
            TimeSlot(
                service_id=svc_derm.id,
                doctor_id=doc_derm.id,
                starts_at=tomorrow_evening,
                ends_at=tomorrow_evening + timedelta(minutes=30),
                capacity=1,
            )
        )
        session.add(
            KnowledgeDocument(
                title="Appointment Policy",
                category="policy",
                source_key="appointment-policy",
                content="Patients should arrive 15 minutes before their consultation and carry photo ID.",
                is_approved=True,
            )
        )
        session.add(
            FAQ(
                question="What documents do I need for registration?",
                answer="Please bring a valid government-issued photo ID and any previous medical records.",
                category="registration",
                is_active=True,
            )
        )

    service = AgentService(tool_client=DatabaseToolClient(session_factory=sessions))
    yield service, sessions
    engine.dispose()


def test_doctor_enquiry_retrieves_live_directory_details(intelligent_agent):
    agent, _ = intelligent_agent
    res = agent.process_turn(
        ConversationRequest(session_id="doc-q1", message="Which doctor handles skin problems?")
    )
    assert res.success is True
    assert res.intent is Intent.DOCTOR_ENQUIRY
    assert "Dr. Priya Nair" in res.message
    assert "09:00" in res.message

    hours_res = agent.process_turn(
        ConversationRequest(session_id="doc-q2", message="What time does Dr. Arjun Mehta start?")
    )
    assert hours_res.success is True
    assert "Dr. Arjun Mehta" in hours_res.message
    assert "08:30" in hours_res.message


def test_multi_turn_booking_flow_with_specialty_and_evening_slots(intelligent_agent):
    agent, _ = intelligent_agent
    first = agent.process_turn(
        ConversationRequest(session_id="multi-1", message="I want to book a visit with a skin specialist")
    )
    assert first.success is True
    assert "Dr. Priya Nair" in first.message

    second = agent.process_turn(
        ConversationRequest(session_id="multi-1", message="Tomorrow evening")
    )
    assert second.success is True
    assert "17:30" in second.message
    assert len(second.data["slots"]) == 1


def test_emergency_triage_and_handoff_persistence(intelligent_agent):
    agent, sessions = intelligent_agent
    emerg = agent.process_turn(
        ConversationRequest(session_id="emerg-1", message="I am having chest pain right now")
    )
    assert emerg.success is True
    assert emerg.intent is Intent.EMERGENCY_ALERT
    assert "+1-555-0199" in emerg.message

    handoff = agent.process_turn(
        ConversationRequest(session_id="handoff-1", message="Please transfer me to reception staff")
    )
    assert handoff.success is True
    assert handoff.intent is Intent.HUMAN_HANDOFF
    with sessions() as session:
        rows = session.scalars(select(HandoffRequest)).all()
        assert len(rows) == 1
        assert rows[0].status == "open"


def test_agent_answers_from_database_knowledge_documents(intelligent_agent):
    agent, _ = intelligent_agent
    kb_res = agent.process_turn(
        ConversationRequest(session_id="kb-1", message="What documents do I need for registration?")
    )
    assert kb_res.success is True
    assert kb_res.intent is Intent.GENERAL_ENQUIRY
    assert "photo ID" in kb_res.message

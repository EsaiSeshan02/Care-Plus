from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app import create_app
from backend.dependencies import get_agent_service, get_database_session
from backend.services.agent_service import AgentService, DatabaseToolClient
from database.config import verify_database_connection
from database.models import Appointment, Base, Service, TimeSlot, ToolExecutionLog


@pytest.fixture
def verification_api(monkeypatch):
    monkeypatch.setenv("CARE_PLUS_ENV", "development")
    monkeypatch.delenv("CARE_PLUS_API_KEY", raising=False)
    monkeypatch.delenv("CARE_PLUS_LLM_API_KEY", raising=False)
    monkeypatch.delenv("CARE_PLUS_LLM_BASE_URL", raising=False)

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

    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_session():
        with sessions() as session:
            yield session

    agent_service = AgentService(tool_client=DatabaseToolClient(session_factory=sessions))
    app = create_app()
    app.dependency_overrides[get_database_session] = override_session
    app.dependency_overrides[get_agent_service] = lambda: agent_service

    with sessions.begin() as session:
        service = Service(name="Verification consultation", duration_minutes=30)
        session.add(service)
        session.flush()
        service_id = service.id
        slot_ids: list[str] = []
        first_start = datetime.now(timezone.utc) + timedelta(days=4)
        for day in range(3):
            starts_at = first_start + timedelta(days=day)
            slot = TimeSlot(
                service_id=service_id,
                starts_at=starts_at,
                ends_at=starts_at + timedelta(minutes=30),
                capacity=1,
            )
            session.add(slot)
            session.flush()
            slot_ids.append(slot.id)

    try:
        with TestClient(app) as client:
            yield client, sessions, engine, service_id, slot_ids
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def _booking_payload(service_id: str, slot_id: str) -> dict[str, str]:
    return {
        "service_id": service_id,
        "time_slot_id": slot_id,
        "patient_name": "Verification Patient",
    }


def test_isolated_database_connection(verification_api):
    _, _, engine, _, _ = verification_api
    verify_database_connection(engine)


def test_agent_turn_http_route_confirms_and_persists_only_after_tool_success(verification_api):
    client, sessions, _, service_id, slot_ids = verification_api
    metadata = {"service_id": service_id, "time_slot_id": slot_ids[0]}
    first = client.post(
        "/api/v1/agent/turn",
        json={
            "session_id": "verification-agent-session",
            "message": "Book appointment on 2030-07-01 at 10:30. My name is Verification Patient.",
            "metadata": metadata,
        },
    )
    assert first.status_code == 200
    assert first.json()["data"]["needs_confirmation"] is True
    assert first.json()["data"]["success"] is True

    confirmed = client.post(
        "/api/v1/agent/turn",
        json={
            "session_id": "verification-agent-session",
            "message": "yes",
            "metadata": metadata,
        },
    )
    assert confirmed.status_code == 200
    assert confirmed.json()["data"]["success"] is True
    assert confirmed.json()["data"]["data"]["status"] == "confirmed"

    with sessions() as session:
        appointments = session.scalars(select(Appointment)).all()
        assert len(appointments) == 1
        assert appointments[0].time_slot_id == slot_ids[0]
        log = session.scalar(select(ToolExecutionLog))
        assert log is not None
        assert log.success is True
        assert "Verification Patient" not in str(log.parameters)
        assert "Verification Patient" not in str(log.result)


def test_agent_turn_missing_service_context_does_not_create_appointment(verification_api):
    client, sessions, _, _, _ = verification_api
    body = {
        "session_id": "verification-no-service",
        "message": "Book appointment on 2030-07-01 at 10:30. My name is Verification Patient.",
    }
    prompt = client.post("/api/v1/agent/turn", json=body)
    assert prompt.status_code == 200
    assert prompt.json()["data"]["needs_confirmation"] is True

    result = client.post(
        "/api/v1/agent/turn",
        json={**body, "message": "yes"},
    )
    assert result.status_code == 200
    assert result.json()["success"] is False
    assert result.json()["error_code"] == "SERVICE_CONTEXT_REQUIRED"
    assert "booked successfully" not in result.json()["message"].lower()

    with sessions() as session:
        assert session.scalar(select(Appointment)) is None


def test_agent_turn_missing_time_slot_does_not_create_appointment(verification_api):
    client, sessions, _, service_id, _ = verification_api
    metadata = {"service_id": service_id}
    body = {
        "session_id": "verification-no-slot",
        "message": "Book appointment on 2030-07-01 at 10:30. My name is Verification Patient.",
        "metadata": metadata,
    }
    prompt = client.post("/api/v1/agent/turn", json=body)
    assert prompt.status_code == 200
    assert prompt.json()["data"]["needs_confirmation"] is True

    result = client.post(
        "/api/v1/agent/turn",
        json={**body, "message": "yes"},
    )
    assert result.status_code == 200
    assert result.json()["success"] is False
    assert result.json()["error_code"] == "TIME_SLOT_NOT_FOUND"
    assert "booked successfully" not in result.json()["message"].lower()

    with sessions() as session:
        assert session.scalar(select(Appointment)) is None


def test_idempotency_key_reuse_for_a_different_booking_is_rejected(verification_api):
    client, sessions, _, service_id, slot_ids = verification_api
    headers = {"Idempotency-Key": "verification-idempotency-key"}
    first = client.post(
        "/api/v1/appointments",
        json=_booking_payload(service_id, slot_ids[0]),
        headers=headers,
    )
    reused = client.post(
        "/api/v1/appointments",
        json=_booking_payload(service_id, slot_ids[1]),
        headers=headers,
    )
    assert first.status_code == 201
    assert reused.status_code == 409
    assert reused.json()["error_code"] == "IDEMPOTENCY_KEY_REUSED"

    with sessions() as session:
        assert len(session.scalars(select(Appointment)).all()) == 1
        unused_slot = session.get(TimeSlot, slot_ids[1])
        assert unused_slot is not None
        assert unused_slot.booked_count == 0


def test_production_without_api_key_fails_closed(verification_api, monkeypatch):
    client, _, _, _, _ = verification_api
    monkeypatch.setenv("CARE_PLUS_ENV", "production")
    monkeypatch.delenv("CARE_PLUS_API_KEY", raising=False)

    response = client.get("/api/v1/users/00000000-0000-0000-0000-000000000001")
    assert response.status_code == 503
    assert response.json()["error_code"] == "API_AUTH_NOT_CONFIGURED"
    assert "DATABASE_URL" not in response.text


def test_validation_error_does_not_echo_submitted_personal_data(verification_api):
    client, _, _, _, _ = verification_api
    response = client.post(
        "/api/v1/users",
        json={
            "full_name": "Verification Patient",
            "email": "not-an-email",
            "phone": "555-0100",
        },
    )
    assert response.status_code == 422
    assert response.json()["error_code"] == "VALIDATION_ERROR"
    assert "Verification Patient" not in response.text
    assert "not-an-email" not in response.text

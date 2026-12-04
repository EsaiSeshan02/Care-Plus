from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from ai_agent.models import ConversationRequest
from backend.app import create_app
from backend.dependencies import get_database_session
from database.models import Appointment, Base, Service, TimeSlot, User


@pytest.fixture
def api():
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
    test_sessions = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_session():
        with test_sessions() as session:
            yield session

    application = create_app()
    application.dependency_overrides[get_database_session] = override_session
    with test_sessions.begin() as session:
        service = Service(name="General consultation", duration_minutes=30)
        session.add(service)
        session.flush()
        service_id = service.id
        slot_ids = []
        first_start = datetime.now(timezone.utc) + timedelta(days=2)
        for index in range(3):
            start = first_start + timedelta(days=index)
            slot = TimeSlot(
                service_id=service.id,
                starts_at=start,
                ends_at=start + timedelta(minutes=30),
                capacity=1,
            )
            session.add(slot)
            session.flush()
            slot_ids.append(slot.id)
    with TestClient(application) as client:
        yield client, test_sessions, service_id, slot_ids
    application.dependency_overrides.clear()
    engine.dispose()


def booking_payload(service_id: str, slot_id: str) -> dict[str, str]:
    return {
        "service_id": service_id,
        "time_slot_id": slot_id,
        "patient_name": "Casey Example",
    }


def test_health_check(api):
    client, _, _, _ = api
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "success": True,
        "message": "Care-Plus API is running",
        "data": {"status": "ok", "database": "ok"},
        "error_code": None,
    }


def test_production_api_key_protects_routes_but_not_health(api, monkeypatch):
    client, _, _, _ = api
    monkeypatch.setenv("CARE_PLUS_ENV", "production")
    monkeypatch.setenv("CARE_PLUS_API_KEY", "local-test-secret")

    assert client.get("/api/v1/users/00000000-0000-0000-0000-000000000001").status_code == 401
    assert client.get(
        "/api/v1/users/00000000-0000-0000-0000-000000000001",
        headers={"X-API-Key": "wrong"},
    ).status_code == 401
    assert client.get(
        "/api/v1/users/00000000-0000-0000-0000-000000000001",
        headers={"X-API-Key": "local-test-secret"},
    ).status_code == 404
    assert client.get("/health").status_code == 200


def test_successful_booking_and_retrieval(api):
    client, _, service_id, slot_ids = api
    created = client.post(
        "/api/v1/appointments",
        json=booking_payload(service_id, slot_ids[0]),
    )
    assert created.status_code == 201
    response_body = created.json()
    assert response_body["success"] is True
    appointment_id = response_body["data"]["id"]
    assert response_body["data"]["status"] == "confirmed"

    retrieved = client.get(f"/api/v1/appointments/{appointment_id}")
    assert retrieved.status_code == 200
    assert retrieved.json()["data"]["id"] == appointment_id


def test_unavailable_slot_and_duplicate_booking_prevention(api):
    client, sessions, service_id, slot_ids = api
    payload = booking_payload(service_id, slot_ids[0])

    first = client.post("/api/v1/appointments", json=payload)
    assert first.status_code == 201

    duplicate = client.post("/api/v1/appointments", json=payload)
    assert duplicate.status_code == 409
    assert duplicate.json()["error_code"] == "SLOT_UNAVAILABLE"

    with sessions() as session:
        assert len(session.scalars(select(Appointment)).all()) == 1


def test_idempotency_key_returns_the_existing_booking(api):
    client, sessions, service_id, slot_ids = api
    payload = booking_payload(service_id, slot_ids[0])
    headers = {"Idempotency-Key": "booking-demo-001"}

    first = client.post("/api/v1/appointments", json=payload, headers=headers)
    retry = client.post("/api/v1/appointments", json=payload, headers=headers)
    assert first.status_code == 201
    assert retry.status_code == 200
    assert retry.json()["data"]["id"] == first.json()["data"]["id"]
    with sessions() as session:
        assert len(session.scalars(select(Appointment)).all()) == 1


def test_cancellation_releases_the_time_slot(api):
    client, sessions, service_id, slot_ids = api
    booked = client.post(
        "/api/v1/appointments",
        json=booking_payload(service_id, slot_ids[0]),
    ).json()["data"]

    cancelled = client.post(f"/api/v1/appointments/{booked['id']}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json()["data"]["status"] == "cancelled"

    with sessions() as session:
        slot = session.get(TimeSlot, slot_ids[0])
        assert slot is not None
        assert slot.booked_count == 0
        assert slot.is_available is True


def test_reschedule_reserves_new_slot_and_releases_old_slot(api):
    client, sessions, service_id, slot_ids = api
    booked = client.post(
        "/api/v1/appointments",
        json=booking_payload(service_id, slot_ids[0]),
    ).json()["data"]

    moved = client.put(
        f"/api/v1/appointments/{booked['id']}/reschedule",
        json={"time_slot_id": slot_ids[1]},
    )
    assert moved.status_code == 200
    assert moved.json()["data"]["time_slot_id"] == slot_ids[1]

    with sessions() as session:
        assert session.get(TimeSlot, slot_ids[0]).booked_count == 0
        assert session.get(TimeSlot, slot_ids[1]).booked_count == 1


def test_reschedule_to_full_slot_keeps_original_booking(api):
    client, sessions, service_id, slot_ids = api
    first = client.post(
        "/api/v1/appointments",
        json=booking_payload(service_id, slot_ids[0]),
    ).json()["data"]
    second = client.post(
        "/api/v1/appointments",
        json=booking_payload(service_id, slot_ids[1]),
    ).json()["data"]

    conflict = client.put(
        f"/api/v1/appointments/{first['id']}/reschedule",
        json={"time_slot_id": slot_ids[1]},
    )
    assert conflict.status_code == 409
    assert conflict.json()["error_code"] == "SLOT_UNAVAILABLE"

    with sessions() as session:
        original = session.get(Appointment, first["id"])
        assert original.time_slot_id == slot_ids[0]
        assert session.get(Appointment, second["id"]).time_slot_id == slot_ids[1]
        assert session.get(TimeSlot, slot_ids[0]).booked_count == 1
        assert session.get(TimeSlot, slot_ids[1]).booked_count == 1


def test_invalid_inputs_and_service_slot_mismatch_are_rejected(api):
    client, sessions, _, slot_ids = api
    invalid = client.post(
        "/api/v1/appointments",
        json={"service_id": "not-a-uuid", "time_slot_id": slot_ids[0]},
    )
    assert invalid.status_code == 422
    assert invalid.json()["error_code"] == "VALIDATION_ERROR"

    with sessions.begin() as session:
        other_service = Service(name="Follow-up consultation", duration_minutes=20)
        session.add(other_service)
        session.flush()
        other_service_id = other_service.id
    mismatch = client.post(
        "/api/v1/appointments",
        json=booking_payload(other_service_id, slot_ids[0]),
    )
    assert mismatch.status_code == 422
    assert mismatch.json()["error_code"] == "SERVICE_SLOT_MISMATCH"


def test_user_creation_and_retrieval(api):
    client, sessions, _, _ = api
    created = client.post(
        "/api/v1/users",
        json={"full_name": "Taylor Example", "email": "taylor@example.com"},
    )
    assert created.status_code == 201
    user_id = created.json()["data"]["id"]
    retrieved = client.get(f"/api/v1/users/{user_id}")
    assert retrieved.status_code == 200
    assert retrieved.json()["data"]["full_name"] == "Taylor Example"

    with sessions() as session:
        assert session.get(User, user_id) is not None


def test_availability_returns_only_real_free_slots(api):
    client, _, service_id, slot_ids = api
    booked = client.post(
        "/api/v1/appointments",
        json=booking_payload(service_id, slot_ids[0]),
    )
    assert booked.status_code == 201

    start = datetime.now(timezone.utc) + timedelta(days=1)
    end = start + timedelta(days=10)
    response = client.get(
        "/api/v1/availability",
        params={
            "service_id": service_id,
            "start_at": start.isoformat(),
            "end_at": end.isoformat(),
        },
    )
    assert response.status_code == 200
    available_ids = {item["time_slot_id"] for item in response.json()["data"]}
    assert slot_ids[0] not in available_ids
    assert slot_ids[1] in available_ids


def test_agent_adapter_uses_explicit_metadata_and_real_tool_interface(api):
    _, sessions, service_id, slot_ids = api
    from backend.services.agent_service import AgentService, DatabaseToolClient

    agent_service = AgentService(
        tool_client=DatabaseToolClient(session_factory=sessions),
    )
    first = agent_service.process_turn(
        ConversationRequest(
            session_id="agent-test-session",
            message="Book appointment on 2030-07-01 at 10:30. My name is Casey Example.",
            metadata={"service_id": service_id, "time_slot_id": slot_ids[2]},
        )
    )
    assert first.needs_confirmation is True
    done = agent_service.process_turn(
        ConversationRequest(
            session_id="agent-test-session",
            message="yes",
            metadata={"service_id": service_id, "time_slot_id": slot_ids[2]},
        )
    )
    assert done.success is True
    assert done.data["status"] == "confirmed"


def test_agent_adapter_does_not_guess_a_missing_service(api):
    _, sessions, _, _ = api
    from backend.services.agent_service import AgentService, DatabaseToolClient

    service = AgentService(tool_client=DatabaseToolClient(session_factory=sessions))
    service.process_turn(
        ConversationRequest(
            session_id="agent-missing-service",
            message="Book appointment on 2030-07-01 at 10:30. My name is Casey Example.",
        )
    )
    result = service.process_turn(
        ConversationRequest(session_id="agent-missing-service", message="yes")
    )
    assert result.success is False
    assert result.error_code == "SERVICE_CONTEXT_REQUIRED"
    with sessions() as session:
        assert session.scalar(select(Appointment)) is None

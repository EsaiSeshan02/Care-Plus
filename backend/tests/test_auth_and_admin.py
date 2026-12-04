from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app import create_app
from backend.dependencies import get_database_session
from backend.services.auth import hash_password
from backend.services.retention import purge_expired_conversations
from database.models import AuditLog, Base, Conversation, Service, TimeSlot, User


@pytest.fixture
def security_api(monkeypatch):
    monkeypatch.setenv("CARE_PLUS_ENV", "development")
    monkeypatch.setenv("CARE_PLUS_AUTH_SECRET", "test-auth-secret-key-for-hmac-jwt-12345")
    monkeypatch.delenv("CARE_PLUS_API_KEY", raising=False)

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

    def override_session():
        with sessions() as session:
            yield session

    app = create_app()
    app.dependency_overrides[get_database_session] = override_session

    with sessions.begin() as session:
        service = Service(name="Clinic Consultation", duration_minutes=30)
        session.add(service)
        staff_user = User(
            full_name="Clinic Staff",
            email="staff@careplus.example",
            role="admin",
            password_hash=hash_password("StaffPass123!"),
            is_active=True,
        )
        session.add(staff_user)
        session.flush()
        start = datetime.now(timezone.utc) + timedelta(days=2)
        slot1 = TimeSlot(service_id=service.id, starts_at=start, ends_at=start + timedelta(minutes=30), capacity=1)
        slot2 = TimeSlot(
            service_id=service.id,
            starts_at=start + timedelta(hours=1),
            ends_at=start + timedelta(hours=1, minutes=30),
            capacity=1,
        )
        session.add_all([slot1, slot2])
        session.flush()
        ctx = {"service_id": service.id, "slot1_id": slot1.id, "slot2_id": slot2.id}

    with TestClient(app) as client:
        yield client, sessions, ctx

    app.dependency_overrides.clear()
    engine.dispose()


def _register(client: TestClient, name: str, email: str) -> tuple[str, str]:
    resp = client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": "PatientPassword1!"},
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    return data["access_token"], data["user"]["id"]


def test_patient_record_level_isolation_enforced(security_api):
    client, _, ctx = security_api
    token_a, user_a_id = _register(client, "Alice Patient", "alice@example.com")
    token_b, _ = _register(client, "Bob Patient", "bob@example.com")

    booked = client.post(
        "/api/v1/appointments",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "service_id": ctx["service_id"],
            "time_slot_id": ctx["slot1_id"],
            "patient_name": "Alice Patient",
        },
    )
    assert booked.status_code == 201
    appt_id = booked.json()["data"]["id"]
    assert booked.json()["data"]["user_id"] == user_a_id

    # Cannot forge another patient's user_id when creating an appointment
    forged = client.post(
        "/api/v1/appointments",
        headers={"Authorization": f"Bearer {token_b}"},
        json={
            "service_id": ctx["service_id"],
            "time_slot_id": ctx["slot2_id"],
            "user_id": user_a_id,
        },
    )
    assert forged.status_code == 403

    # Patient A sees their own appointment
    own_list = client.get("/api/v1/appointments", headers={"Authorization": f"Bearer {token_a}"})
    assert own_list.status_code == 200
    assert [a["id"] for a in own_list.json()["data"]] == [appt_id]

    # Patient B cannot read, cancel, reschedule, or read Patient A's profile/reminders
    assert client.get(f"/api/v1/appointments/{appt_id}", headers={"Authorization": f"Bearer {token_b}"}).status_code == 403
    assert client.post(f"/api/v1/appointments/{appt_id}/cancel", headers={"Authorization": f"Bearer {token_b}"}).status_code == 403
    assert client.put(
        f"/api/v1/appointments/{appt_id}/reschedule",
        headers={"Authorization": f"Bearer {token_b}"},
        json={"time_slot_id": ctx["slot2_id"]},
    ).status_code == 403
    assert client.get(f"/api/v1/users/{user_a_id}", headers={"Authorization": f"Bearer {token_b}"}).status_code == 403


def test_admin_rbac_slot_generation_and_retention(security_api):
    client, sessions, ctx = security_api
    patient_token, _ = _register(client, "Pat Only", "patonly@example.com")

    # Patient cannot access admin endpoints
    assert client.get("/api/v1/admin/doctors", headers={"Authorization": f"Bearer {patient_token}"}).status_code == 403
    assert client.get("/api/v1/admin/doctors").status_code == 401

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "staff@careplus.example", "password": "StaffPass123!"},
    )
    assert login.status_code == 200
    staff_token = login.json()["data"]["access_token"]
    staff_headers = {"Authorization": f"Bearer {staff_token}"}

    # Staff creates a doctor and generates schedule slots
    created_doc = client.post(
        "/api/v1/admin/doctors",
        headers=staff_headers,
        json={
            "full_name": "Dr. Meera Iyer",
            "qualification": "MD",
            "specialization": "Pediatrics",
            "available_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "start_time": "09:00",
            "end_time": "11:00",
            "appointment_duration_minutes": 30,
            "service_ids": [ctx["service_id"]],
        },
    )
    assert created_doc.status_code == 201
    doc_id = created_doc.json()["data"]["id"]

    future_day = (datetime.now(timezone.utc) + timedelta(days=5)).date().isoformat()
    generated = client.post(
        "/api/v1/admin/time-slots/generate",
        headers=staff_headers,
        json={
            "service_id": ctx["service_id"],
            "doctor_id": doc_id,
            "start_date": future_day,
            "days": 1,
            "timezone_offset": "+00:00",
        },
    )
    assert generated.status_code == 200
    assert generated.json()["data"]["created"] == 4

    # Retention purge removes expired conversations while keeping fresh ones
    with sessions.begin() as session:
        old_conv = Conversation(session_id="expired-sess", role="user", content="Old turn")
        new_conv = Conversation(session_id="fresh-sess", role="user", content="Fresh turn")
        session.add_all([old_conv, new_conv])
        session.flush()
        old_conv.created_at = datetime.now(timezone.utc) - timedelta(days=45)

    with sessions.begin() as session:
        purged = purge_expired_conversations(session, retention_days=30)
        assert purged["conversations_deleted"] == 1

    with sessions() as session:
        remaining = [c.session_id for c in session.scalars(select(Conversation)).all()]
        assert remaining == ["fresh-sess"]
        audits = session.scalars(select(AuditLog)).all()
        assert len(audits) >= 3

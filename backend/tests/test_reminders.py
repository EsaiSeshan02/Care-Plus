from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app import create_app
from backend.dependencies import get_database_session
from backend.services.reminders import process_due_reminders
from database.models import AppointmentReminder, Base, Service, TimeSlot, User


@pytest.fixture
def reminders_api(monkeypatch):
    monkeypatch.setenv("CARE_PLUS_ENV", "development")
    monkeypatch.delenv("CARE_PLUS_API_KEY", raising=False)
    monkeypatch.delenv("CARE_PLUS_SMTP_HOST", raising=False)
    monkeypatch.delenv("CARE_PLUS_SMTP_FROM", raising=False)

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
        service = Service(name="Reminder Consultation", duration_minutes=30)
        session.add(service)
        user_email = User(
            full_name="Pat Email",
            email="pat@example.com",
            reminder_opt_in=True,
            reminder_channel="email",
            reminder_offset_minutes=60,
        )
        user_in_app = User(
            full_name="Pat App",
            email="patapp@example.com",
            reminder_opt_in=True,
            reminder_channel="in_app",
            reminder_offset_minutes=60,
        )
        session.add_all([user_email, user_in_app])
        session.flush()

        slot1_start = datetime.now(timezone.utc) + timedelta(minutes=30)
        slot2_start = datetime.now(timezone.utc) + timedelta(days=3)
        slot1 = TimeSlot(
            service_id=service.id,
            starts_at=slot1_start,
            ends_at=slot1_start + timedelta(minutes=30),
            capacity=5,
        )
        slot2 = TimeSlot(
            service_id=service.id,
            starts_at=slot2_start,
            ends_at=slot2_start + timedelta(minutes=30),
            capacity=5,
        )
        session.add_all([slot1, slot2])
        session.flush()
        data_ids = {
            "service_id": service.id,
            "user_email_id": user_email.id,
            "user_in_app_id": user_in_app.id,
            "slot1_id": slot1.id,
            "slot2_id": slot2.id,
        }

    with TestClient(app) as client:
        yield client, sessions, data_ids

    app.dependency_overrides.clear()
    engine.dispose()


def test_reminder_lifecycle_and_honest_unconfigured_failure(reminders_api):
    client, sessions, ids = reminders_api

    booked_email = client.post(
        "/api/v1/appointments",
        json={"service_id": ids["service_id"], "time_slot_id": ids["slot1_id"], "user_id": ids["user_email_id"]},
    )
    assert booked_email.status_code == 201
    appt_email_id = booked_email.json()["data"]["id"]

    booked_app = client.post(
        "/api/v1/appointments",
        json={"service_id": ids["service_id"], "time_slot_id": ids["slot1_id"], "user_id": ids["user_in_app_id"]},
    )
    assert booked_app.status_code == 201
    appt_app_id = booked_app.json()["data"]["id"]

    # Process reminders now (remind_at was clamped to now since slot1 is 30 min out)
    with sessions.begin() as session:
        counts = process_due_reminders(session, now=datetime.now(timezone.utc) + timedelta(minutes=1))
        assert counts["processed"] == 2
        assert counts["sent"] == 1
        assert counts["failed_unconfigured"] == 1

    with sessions() as session:
        rem_email = session.scalar(
            select(AppointmentReminder).where(AppointmentReminder.appointment_id == appt_email_id)
        )
        rem_app = session.scalar(
            select(AppointmentReminder).where(AppointmentReminder.appointment_id == appt_app_id)
        )
        assert rem_email is not None and rem_email.status == "failed_unconfigured"
        assert rem_app is not None and rem_app.status == "sent" and rem_app.sent_at is not None

    # Reschedule moves reminder back to scheduled and updates remind_at
    moved = client.put(
        f"/api/v1/appointments/{appt_email_id}/reschedule",
        json={"time_slot_id": ids["slot2_id"]},
    )
    assert moved.status_code == 200
    with sessions() as session:
        rem_email = session.scalar(
            select(AppointmentReminder).where(AppointmentReminder.appointment_id == appt_email_id)
        )
        assert rem_email is not None
        assert rem_email.status == "scheduled"
        assert rem_email.sent_at is None

    # Cancel cancels pending reminder
    cancelled = client.post(f"/api/v1/appointments/{appt_email_id}/cancel")
    assert cancelled.status_code == 200
    with sessions() as session:
        rem_email = session.scalar(
            select(AppointmentReminder).where(AppointmentReminder.appointment_id == appt_email_id)
        )
        assert rem_email is not None and rem_email.status == "cancelled"


def test_user_can_update_reminder_preferences(reminders_api):
    client, _, ids = reminders_api
    resp = client.put(
        f"/api/v1/users/{ids['user_email_id']}/reminder-preferences",
        json={
            "reminder_opt_in": True,
            "reminder_channel": "in_app",
            "reminder_offset_minutes": 120,
        },
    )
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert body["reminder_channel"] == "in_app"
    assert body["reminder_offset_minutes"] == 120

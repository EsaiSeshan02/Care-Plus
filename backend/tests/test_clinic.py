from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app import create_app
from backend.dependencies import get_database_session
from database.models import Base
from database.seed_clinic import seed_clinic_data


@pytest.fixture
def clinic_api(monkeypatch):
    monkeypatch.setenv("CARE_PLUS_ENV", "development")
    monkeypatch.delenv("CARE_PLUS_API_KEY", raising=False)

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

    with sessions.begin() as session:
        seed_clinic_data(session, now=datetime.now(timezone.utc))

    def override_session():
        with sessions() as session:
            yield session

    app = create_app()
    app.dependency_overrides[get_database_session] = override_session
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_clinic_profile_departments_doctors_and_faqs_endpoints(clinic_api):
    profile = clinic_api.get("/api/v1/clinic")
    assert profile.status_code == 200
    assert profile.json()["data"]["name"] == "Care Plus"

    departments = clinic_api.get("/api/v1/departments")
    assert departments.status_code == 200
    assert len(departments.json()["data"]) >= 4

    doctors = clinic_api.get("/api/v1/doctors", params={"specialization": "Cardiology"})
    assert doctors.status_code == 200
    doc_list = doctors.json()["data"]
    assert len(doc_list) == 1
    assert doc_list[0]["full_name"] == "Dr. Arjun Mehta"

    detail = clinic_api.get(f"/api/v1/doctors/{doc_list[0]['id']}")
    assert detail.status_code == 200
    assert detail.json()["data"]["upcoming_open_slots_count"] > 0

    faqs = clinic_api.get("/api/v1/faqs")
    assert faqs.status_code == 200
    assert len(faqs.json()["data"]) >= 4

    kb = clinic_api.get("/api/v1/knowledge/search", params={"q": "opening hours Sunday"})
    assert kb.status_code == 200
    assert len(kb.json()["data"]) >= 1
    assert any("source" in item for item in kb.json()["data"])


def test_availability_supports_doctor_filter(clinic_api):
    doctors = clinic_api.get("/api/v1/doctors", params={"specialization": "Dermatology"}).json()["data"]
    doctor = doctors[0]
    start = datetime.now(timezone.utc)
    end = start + timedelta(days=10)
    avail = clinic_api.get(
        "/api/v1/availability",
        params={"start_at": start.isoformat(), "end_at": end.isoformat(), "doctor_id": doctor["id"]},
    )
    assert avail.status_code == 200
    slots = avail.json()["data"]
    assert len(slots) > 0
    assert all(slot["doctor_id"] == doctor["id"] for slot in slots)

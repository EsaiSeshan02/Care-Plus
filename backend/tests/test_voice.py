from __future__ import annotations

import base64
import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app import create_app
from backend.dependencies import get_database_session
from database.models import Base


@pytest.fixture
def voice_client(monkeypatch):
    monkeypatch.setenv("CARE_PLUS_ENV", "development")
    monkeypatch.delenv("CARE_PLUS_API_KEY", raising=False)
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_session():
        with sessions() as session:
            yield session

    app = create_app()
    app.dependency_overrides[get_database_session] = override_session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    engine.dispose()


def test_voice_status_rejects_placeholders_and_hides_secrets(voice_client, monkeypatch):
    monkeypatch.setenv("LIVEKIT_URL", "wss://your-livekit-host")
    monkeypatch.setenv("LIVEKIT_API_KEY", "replace_with_livekit_api_key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "replace_with_livekit_api_secret")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    status = voice_client.get("/api/v1/voice/status")
    assert status.status_code == 200
    data = status.json()["data"]
    assert data["livekit_configured"] is False
    assert data["stt_configured"] is False
    assert data["tts_configured"] is False
    assert data["mode"] == "browser_fallback"
    assert "replace_with" not in status.text

    token_resp = voice_client.post("/api/v1/voice/token", json={"session_id": "sess-1"})
    assert token_resp.status_code == 503
    assert token_resp.json()["error_code"] == "LIVEKIT_NOT_CONFIGURED"


def test_voice_token_generates_valid_hs256_jwt_when_configured(voice_client, monkeypatch):
    monkeypatch.setenv("LIVEKIT_URL", "wss://careplus.livekit.cloud")
    monkeypatch.setenv("LIVEKIT_API_KEY", "lk_test_key_123456")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "lk_test_secret_1234567890")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-openai-key-123456")

    status = voice_client.get("/api/v1/voice/status")
    assert status.status_code == 200
    assert status.json()["data"]["livekit_configured"] is True
    assert status.json()["data"]["mode"] == "livekit"
    assert "lk_test_secret" not in status.text

    token_resp = voice_client.post(
        "/api/v1/voice/token",
        json={"session_id": "patient-session-42", "participant_name": "Alex"},
    )
    assert token_resp.status_code == 200
    body = token_resp.json()["data"]
    assert body["url"] == "wss://careplus.livekit.cloud"
    assert "lk_test_secret" not in token_resp.text

    parts = body["token"].split(".")
    assert len(parts) == 3
    signing_input = f"{parts[0]}.{parts[1]}".encode("ascii")
    expected_sig = base64.urlsafe_b64encode(
        hmac.new(b"lk_test_secret_1234567890", signing_input, hashlib.sha256).digest()
    ).rstrip(b"=").decode("ascii")
    assert parts[2] == expected_sig

    padded_payload = parts[1] + "=" * (-len(parts[1]) % 4)
    claims = json.loads(base64.urlsafe_b64decode(padded_payload))
    assert claims["iss"] == "lk_test_key_123456"
    assert claims["video"]["room"] == "care-plus-patient-session-42"

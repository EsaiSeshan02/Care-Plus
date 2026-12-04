"""Unit and API tests for POST /api/v1/livekit/token."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
import pytest

from backend.app import create_app


@pytest.fixture
def livekit_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CARE_PLUS_ENV", "development")
    monkeypatch.delenv("CARE_PLUS_API_KEY", raising=False)
    monkeypatch.setenv("LIVEKIT_URL", "wss://test-clinic.livekit.cloud")
    monkeypatch.setenv("LIVEKIT_API_KEY", "test-api-key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "test-api-secret-value-at-least-32-chars")
    monkeypatch.setenv("LIVEKIT_TOKEN_TTL_SECONDS", "600")


def test_create_livekit_token_success_and_grants(livekit_env: None) -> None:
    captured: dict[str, object] = {}

    class FakeAccessToken:
        def __init__(self, api_key: str, api_secret: str) -> None:
            captured["api_key"] = api_key
            captured["api_secret"] = api_secret

        def with_identity(self, identity: str) -> "FakeAccessToken":
            captured["identity"] = identity
            return self

        def with_ttl(self, ttl: timedelta) -> "FakeAccessToken":
            captured["ttl"] = ttl
            return self

        def with_grants(self, grants: object) -> "FakeAccessToken":
            captured["grants"] = grants
            return self

        def with_name(self, name: str) -> "FakeAccessToken":
            captured["name"] = name
            return self

        def to_jwt(self) -> str:
            return "fake.jwt.token"

    with patch("backend.services.livekit_service.livekit_api.AccessToken", FakeAccessToken):
        client = TestClient(create_app())
        resp = client.post(
            "/api/v1/livekit/token",
            json={
                "room_name": "careplus-room-1",
                "participant_identity": "patient-1234",
                "participant_name": "Maya Lin",
            },
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    data = body["data"]
    assert data["server_url"] == "wss://test-clinic.livekit.cloud"
    assert data["participant_token"] == "fake.jwt.token"
    assert data["room_name"] == "careplus-room-1"
    assert data["participant_identity"] == "patient-1234"

    expires_at = datetime.fromisoformat(data["expires_at"])
    remaining = expires_at - datetime.now(timezone.utc)
    assert timedelta(seconds=550) <= remaining <= timedelta(seconds=610)

    assert captured["ttl"] == timedelta(seconds=600)
    grants = captured["grants"]
    assert grants.room_join is True
    assert grants.room == "careplus-room-1"
    assert grants.can_publish is True
    assert grants.can_subscribe is True
    assert grants.can_publish_data is True
    assert grants.can_publish_sources == ["microphone"]
    assert grants.room_create is False
    assert grants.room_admin is False


def test_create_livekit_token_missing_config_returns_503(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CARE_PLUS_ENV", "development")
    monkeypatch.delenv("CARE_PLUS_API_KEY", raising=False)
    monkeypatch.delenv("LIVEKIT_URL", raising=False)
    monkeypatch.delenv("LIVEKIT_API_KEY", raising=False)
    monkeypatch.delenv("LIVEKIT_API_SECRET", raising=False)

    client = TestClient(create_app())
    resp = client.post("/api/v1/livekit/token", json={})
    assert resp.status_code == 503
    body = resp.json()
    assert body["success"] is False
    assert body["error_code"] == "LIVEKIT_NOT_CONFIGURED"


def test_create_livekit_token_invalid_room_name_returns_422(livekit_env: None) -> None:
    client = TestClient(create_app())
    resp = client.post(
        "/api/v1/livekit/token",
        json={"room_name": "bad room!@#"},
    )
    assert resp.status_code == 422
    assert resp.json()["error_code"] == "VALIDATION_ERROR"


def test_create_livekit_token_reserved_identity_returns_422(livekit_env: None) -> None:
    client = TestClient(create_app())
    resp = client.post(
        "/api/v1/livekit/token",
        json={"participant_identity": "agent-impersonator"},
    )
    assert resp.status_code == 422
    assert resp.json()["error_code"] == "VALIDATION_ERROR"


def test_create_livekit_token_requires_api_key_in_production(
    monkeypatch: pytest.MonkeyPatch,
    livekit_env: None,
) -> None:
    monkeypatch.setenv("CARE_PLUS_ENV", "production")
    monkeypatch.setenv("CARE_PLUS_API_KEY", "prod-secret-key")

    client = TestClient(create_app())
    unauth = client.post("/api/v1/livekit/token", json={})
    assert unauth.status_code == 401
    assert unauth.json()["error_code"] == "UNAUTHORIZED"

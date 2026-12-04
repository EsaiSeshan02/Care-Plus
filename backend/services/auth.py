"""Password hashing (scrypt) and HMAC-SHA256 Bearer token authentication."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Any

from database.models import User

from ..config import BackendSettings, get_settings
from ..errors import BackendError

# Ephemeral per-process signing key used only in local development when
# CARE_PLUS_AUTH_SECRET is unset. Non-development environments fail closed.
_DEV_EPHEMERAL_SECRET = secrets.token_urlsafe(32)


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(token_part: str) -> bytes:
    padding = "=" * (-len(token_part) % 4)
    return base64.urlsafe_b64decode(token_part + padding)


def hash_password(password: str) -> str:
    """Hash a password with per-user salt using stdlib hashlib.scrypt."""

    salt = secrets.token_hex(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("ascii"),
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return f"scrypt${salt}${derived.hex()}"


def verify_password(password: str, stored_hash: str | None) -> bool:
    """Verify a password against a stored scrypt hash in constant time."""

    if not stored_hash or not stored_hash.startswith("scrypt$"):
        return False
    parts = stored_hash.split("$", 2)
    if len(parts) != 3:
        return False
    _, salt, expected_hex = parts
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("ascii"),
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return hmac.compare_digest(derived.hex(), expected_hex)


def _signing_secret(settings: BackendSettings | None = None) -> bytes:
    cfg = settings or get_settings()
    if cfg.auth_secret:
        return cfg.auth_secret.encode("utf-8")
    if cfg.environment != "development":
        raise BackendError(
            503,
            "PATIENT_AUTH_NOT_CONFIGURED",
            "Patient authentication and record-level authorization are not configured",
        )
    return _DEV_EPHEMERAL_SECRET.encode("utf-8")


def issue_access_token(user: User, *, ttl_seconds: int = 86400) -> tuple[str, int]:
    """Create a signed HS256 access token carrying user ID and role."""

    secret = _signing_secret()
    now = int(time.time())
    exp = now + ttl_seconds
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": user.id,
        "role": user.role,
        "iat": now,
        "exp": exp,
    }
    encoded_header = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    encoded_payload = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    sig = _b64url_encode(hmac.new(secret, signing_input, hashlib.sha256).digest())
    return f"{encoded_header}.{encoded_payload}.{sig}", ttl_seconds


def decode_access_token(token: str) -> dict[str, Any]:
    """Validate signature and expiry of a Bearer token."""

    secret = _signing_secret()
    parts = token.strip().split(".")
    if len(parts) != 3:
        raise BackendError(401, "INVALID_TOKEN", "Authentication token is malformed")
    encoded_header, encoded_payload, provided_sig = parts
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    expected_sig = _b64url_encode(hmac.new(secret, signing_input, hashlib.sha256).digest())
    if not hmac.compare_digest(provided_sig, expected_sig):
        raise BackendError(401, "INVALID_TOKEN", "Authentication token signature is invalid")
    try:
        claims = json.loads(_b64url_decode(encoded_payload))
    except Exception as exc:
        raise BackendError(401, "INVALID_TOKEN", "Authentication token payload is unreadable") from exc
    exp = claims.get("exp")
    if not isinstance(exp, int) or exp < int(time.time()):
        raise BackendError(401, "TOKEN_EXPIRED", "Authentication token has expired")
    if not claims.get("sub"):
        raise BackendError(401, "INVALID_TOKEN", "Authentication token is missing subject")
    return claims

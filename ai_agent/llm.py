from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Optional


class LLMConfigurationError(RuntimeError):
    pass


class LLMProvider:
    """Minimal client for an OpenAI-compatible chat-completions API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout_seconds: float = 8.0,
    ) -> None:
        self.api_key = api_key or os.getenv("CARE_PLUS_LLM_API_KEY") or os.getenv("LLM_API_KEY")
        self.base_url = (
            base_url or os.getenv("CARE_PLUS_LLM_BASE_URL") or os.getenv("LLM_BASE_URL", "")
        ).rstrip("/")
        self.model = (
            model or os.getenv("CARE_PLUS_LLM_MODEL") or os.getenv("LLM_MODEL") or "gpt-4o-mini"
        )
        self.timeout_seconds = timeout_seconds

    def classify_and_extract(self, message: str, history: str) -> Optional[dict[str, Any]]:
        """Ask the provider for a JSON intent/slot result."""

        if not self.api_key or not self.base_url:
            return None

        prompt = (
            "Return only valid JSON with keys intent, slots, and confidence. "
            "intent must be one of BOOK_APPOINTMENT, CHECK_AVAILABILITY, "
            "RESCHEDULE_APPOINTMENT, CANCEL_APPOINTMENT, GENERAL_ENQUIRY, "
            "HUMAN_HANDOFF. slots may contain date, time, appointment_id, "
            "patient_name, and notes. Never invent missing values."
        )
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": f"Conversation:\n{history}\n\nNew message:\n{message}"},
            ],
            "temperature": 0,
            "response_format": {"type": "json_object"},
        }
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                body = json.loads(response.read().decode("utf-8"))
            content = body["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return parsed if isinstance(parsed, dict) else None
        except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError, OSError):
            return None

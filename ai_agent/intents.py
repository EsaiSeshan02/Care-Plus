import re
from typing import Any

from .models import Intent


def classify_intent(message: str) -> Intent:
    """Use fast deterministic rules before an optional LLM call."""

    text = message.lower().strip()
    if any(word in text for word in ("speak to human", "talk to a person", "human agent", "representative")):
        return Intent.HUMAN_HANDOFF
    if any(word in text for word in ("cancel", "remove appointment", "delete appointment")):
        return Intent.CANCEL_APPOINTMENT
    if any(word in text for word in ("reschedule", "move appointment", "change appointment")):
        return Intent.RESCHEDULE_APPOINTMENT
    if any(word in text for word in ("available", "availability", "open slot", "free slot")):
        return Intent.CHECK_AVAILABILITY
    if any(word in text for word in ("book", "schedule", "appointment", "visit")):
        return Intent.BOOK_APPOINTMENT
    return Intent.GENERAL_ENQUIRY


DATE_PATTERN = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|"
    r"(?:0?[1-9]|[12]\d|3[01])[/.-](?:0?[1-9]|1[0-2])[/.-]\d{4}|"
    r"(?:today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b)",
    re.IGNORECASE,
)
TIME_PATTERN = re.compile(
    r"\b(?:"
    r"(?:[01]\d|2[0-3]):[0-5]\d"
    r"|(?:0?[1-9]|1[0-2])\s*(?:am|pm)"
    r")\b",
    re.IGNORECASE,
)


def extract_slots(message: str) -> dict[str, Any]:
    """Extract common appointment fields without guessing ambiguous values."""

    slots: dict[str, Any] = {}
    date_match = DATE_PATTERN.search(message)
    time_match = TIME_PATTERN.search(message)
    if date_match:
        slots["date"] = date_match.group(0).lower()
    if time_match:
        slots["time"] = time_match.group(0).lower()

    appointment_match = re.search(r"\b(?:appointment|booking)\s*(?:id|number)?\s*[:#]?\s*([A-Za-z0-9-]+)",
                                  message, re.IGNORECASE)
    if appointment_match:
        candidate = appointment_match.group(1)
        if candidate.lower() not in {"appointment", "booking", "id", "number"}:
            slots["appointment_id"] = candidate

    name_match = re.search(r"\b(?:my name is|i am)\s+([A-Za-z][A-Za-z '-]{1,49})", message, re.IGNORECASE)
    if name_match:
        slots["patient_name"] = name_match.group(1).strip()
    return slots


def is_affirmative(message: str) -> bool:
    return message.lower().strip() in {"yes", "yeah", "yep", "confirm", "correct", "go ahead", "please do"}


def is_negative(message: str) -> bool:
    return message.lower().strip() in {"no", "nope", "cancel", "stop", "don't", "do not"}

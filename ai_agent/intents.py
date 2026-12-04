from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from typing import Any

from .models import Intent

_EMERGENCY_PHRASES = (
    "chest pain",
    "heart attack",
    "cannot breathe",
    "can't breathe",
    "difficulty breathing",
    "shortness of breath",
    "severe bleeding",
    "unconscious",
    "stroke",
    "fainting",
    "emergency",
    "suicidal",
    "overdose",
)

_SPECIALTY_SYNONYMS: dict[str, tuple[str, ...]] = {
    "Dermatology": ("skin", "rash", "acne", "eczema", "dermatologist", "dermatology", "hair loss"),
    "Cardiology": ("heart", "cardiac", "cardiologist", "cardiology", "blood pressure", "bp", "ecg"),
    "Pediatrics": ("child", "children", "kids", "baby", "infant", "pediatric", "pediatrician", "pediatrics"),
    "General Medicine": ("general", "fever", "cold", "cough", "checkup", "primary care", "physician"),
}

_WEEKDAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}

DATE_PATTERN = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|"
    r"(?:0?[1-9]|[12]\d|3[01])[/.-](?:0?[1-9]|1[0-2])[/.-]\d{4}|"
    r"day after tomorrow|today|tomorrow|"
    r"(?:next\s+)?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b",
    re.IGNORECASE,
)

TIME_PATTERN = re.compile(
    r"\b(?:"
    r"(?:[01]?\d|2[0-3]):[0-5]\d(?:\s*(?:am|pm))?"
    r"|(?:0?[1-9]|1[0-2])\s*(?:am|pm)"
    r")\b",
    re.IGNORECASE,
)


def is_greeting(message: str) -> bool:
    cleaned = re.sub(r"[^a-z\s]", "", message.lower()).strip()
    return cleaned in {
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
        "greetings",
    }


def classify_intent(message: str) -> Intent:
    """Use fast deterministic rules before an optional LLM call."""

    text = message.lower().strip()
    if any(phrase in text for phrase in _EMERGENCY_PHRASES):
        return Intent.EMERGENCY_ALERT
    if any(
        re.search(rf"\b{re.escape(phrase)}\b", text)
        for phrase in (
            "speak to human",
            "talk to human",
            "talk to a person",
            "human agent",
            "human staff",
            "reception staff",
            "representative",
            "transfer me",
        )
    ):
        return Intent.HUMAN_HANDOFF
    if any(
        re.search(rf"\b{re.escape(phrase)}\b", text)
        for phrase in ("cancel", "remove appointment", "delete appointment", "cancel my booking")
    ):
        return Intent.CANCEL_APPOINTMENT
    if any(
        re.search(rf"\b{re.escape(phrase)}\b", text)
        for phrase in ("reschedule", "move appointment", "change appointment", "change my appointment")
    ):
        return Intent.RESCHEDULE_APPOINTMENT
    if any(
        re.search(rf"\b{re.escape(phrase)}\b", text)
        for phrase in (
            "which doctor",
            "what time does dr",
            "until what time",
            "tell me about the doctors",
            "doctor work on",
            "doctors available",
            "specialist",
            "cardiologist",
            "dermatologist",
            "pediatrician",
        )
    ) and not any(re.search(rf"\b{word}\b", text) for word in ("book", "schedule", "appointment")):
        if "available" in text or "earliest" in text or "after" in text:
            return Intent.CHECK_AVAILABILITY
        return Intent.DOCTOR_ENQUIRY
    if any(
        re.search(rf"\b{re.escape(phrase)}\b", text)
        for phrase in (
            "available",
            "availability",
            "open slot",
            "free slot",
            "earliest",
            "anyone free",
            "is a ",
            "after ",
        )
    ) and any(
        word in text
        for word in ("slot", "today", "tomorrow", "available", "availability", "earliest", "after", "am", "pm", "morning", "evening")
    ):
        return Intent.CHECK_AVAILABILITY
    if any(
        re.search(rf"\b{re.escape(phrase)}\b", text)
        for phrase in (
            "book",
            "schedule",
            "appointment",
            "visit",
            "meet a",
            "see a doctor",
            "see dr",
            "need a heart",
            "need a skin",
        )
    ):
        return Intent.BOOK_APPOINTMENT
    if any(re.search(rf"\b{word}\b", text) for word in ("doctor", "doctors", "dr")):
        return Intent.DOCTOR_ENQUIRY
    return Intent.GENERAL_ENQUIRY


def resolve_date_expression(raw_date: str, *, reference_date: date | None = None) -> str | None:
    """Resolve natural date text into ISO YYYY-MM-DD when unambiguous."""

    text = raw_date.strip().lower()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return text
    slash_match = re.fullmatch(r"(0?[1-9]|[12]\d|3[01])[/.-](0?[1-9]|1[0-2])[/.-](\d{4})", text)
    if slash_match:
        day, month, year = map(int, slash_match.groups())
        try:
            return date(year, month, day).isoformat()
        except ValueError:
            return None

    today = reference_date or datetime.now(timezone.utc).date()
    if text == "today":
        return today.isoformat()
    if text == "tomorrow":
        return (today + timedelta(days=1)).isoformat()
    if text == "day after tomorrow":
        return (today + timedelta(days=2)).isoformat()

    cleaned = text.removeprefix("next ").strip()
    if cleaned in _WEEKDAYS:
        target_wd = _WEEKDAYS[cleaned]
        days_ahead = (target_wd - today.weekday()) % 7
        if days_ahead == 0 and text.startswith("next "):
            days_ahead = 7
        return (today + timedelta(days=days_ahead)).isoformat()
    return None


def _normalize_time_text(raw_time: str) -> str:
    text = raw_time.strip().upper()
    for pattern in ("%H:%M", "%I:%M %p", "%I %p", "%I%p"):
        try:
            parsed = datetime.strptime(text.replace("  ", " "), pattern).time()
            return parsed.strftime("%H:%M")
        except ValueError:
            continue
    return raw_time.lower()


def extract_slots(message: str) -> dict[str, Any]:
    """Extract common appointment, doctor, and time-window fields without guessing."""

    slots: dict[str, Any] = {}
    text_lower = message.lower()

    date_match = DATE_PATTERN.search(message)
    if date_match:
        raw_date = date_match.group(0).lower()
        slots["date_raw"] = raw_date
        resolved = resolve_date_expression(raw_date)
        slots["date"] = resolved or raw_date

    after_match = re.search(r"\bafter\s+((?:0?[1-9]|1[0-2]|1\d|2[0-3])(?::[0-5]\d)?\s*(?:am|pm)?)\b", text_lower)
    if after_match:
        after_time = _normalize_time_text(after_match.group(1))
        if ":" in after_time:
            slots["after_time"] = after_time
    else:
        time_match = TIME_PATTERN.search(message)
        if time_match:
            slots["time"] = _normalize_time_text(time_match.group(0))

    if "morning" in text_lower:
        slots["time_window"] = "morning"
    elif "afternoon" in text_lower:
        slots["time_window"] = "afternoon"
    elif "evening" in text_lower:
        slots["time_window"] = "evening"

    for specialty, keywords in _SPECIALTY_SYNONYMS.items():
        if any(re.search(rf"\b{re.escape(kw)}\b", text_lower) for kw in keywords):
            slots["specialization"] = specialty
            break

    doctor_match = re.search(r"\bdr\.?\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)", message, re.IGNORECASE)
    if doctor_match:
        candidate_doc = doctor_match.group(1).strip()
        if candidate_doc.lower() not in {"x", "is", "available", "start", "work"}:
            slots["doctor_query"] = candidate_doc

    appointment_match = re.search(
        r"\b(?:appointment|booking)\s*(?:id|number|ref|reference)?\s*[:#]?\s*([A-Za-z0-9-]+)",
        message,
        re.IGNORECASE,
    )
    if appointment_match:
        candidate = appointment_match.group(1)
        if candidate.lower() not in {"appointment", "booking", "id", "number", "to", "on", "for", "with"}:
            slots["appointment_id"] = candidate

    name_match = re.search(
        r"\b(?:my name is|i am|i'm|patient name is|for patient)\s+([A-Za-z][A-Za-z '-]{1,49})",
        message,
        re.IGNORECASE,
    )
    if name_match:
        slots["patient_name"] = name_match.group(1).strip().rstrip(".")

    if "earliest" in text_lower or "first available" in text_lower or "soonest" in text_lower:
        slots["earliest"] = True

    return slots


def is_affirmative(message: str) -> bool:
    return message.lower().strip().rstrip(".!") in {
        "yes",
        "yeah",
        "yep",
        "confirm",
        "correct",
        "go ahead",
        "please do",
        "ok",
        "okay",
        "sure",
    }


def is_negative(message: str) -> bool:
    return message.lower().strip().rstrip(".!") in {"no", "nope", "cancel", "stop", "don't", "do not", "nevermind"}

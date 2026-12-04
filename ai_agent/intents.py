<<<<<<< HEAD
from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
=======
import re
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
from typing import Any

from .models import Intent

<<<<<<< HEAD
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

=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

def classify_intent(message: str) -> Intent:
    """Use fast deterministic rules before an optional LLM call."""

    text = message.lower().strip()
<<<<<<< HEAD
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
=======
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
    r"(?:0?[1-9]|1[0-2])(?::[0-5]\d)?\s*(?:am|pm)"
    r"|(?:[01]\d|2[0-3]):[0-5]\d"
    r")\b",
    re.IGNORECASE,
)

_SPOKEN_HOURS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
}
_SPOKEN_ONES = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9,
}
_SPOKEN_TEENS = {
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
_SPOKEN_TENS = {
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
}

_SPOKEN_TIME_PATTERN = re.compile(
    r"\b(?P<hour>one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
    r"(?:\s+(?P<minutes>"
    r"(?:oh\s+(?:one|two|three|four|five|six|seven|eight|nine))"
    r"|(?:ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen)"
    r"|(?:(?:twenty|thirty|forty|fifty)(?:\s+(?:one|two|three|four|five|six|seven|eight|nine))?)"
    r"))?"
    r"\s+(?P<meridiem>a\.?m\.?|p\.?m\.?)\b",
    re.IGNORECASE,
)


def _parse_spoken_minutes(raw: str | None) -> str:
    if not raw:
        return ""
    tokens = raw.lower().split()
    if tokens[0] == "oh" and len(tokens) == 2 and tokens[1] in _SPOKEN_ONES:
        return f":{_SPOKEN_ONES[tokens[1]]:02d}"
    if len(tokens) == 1 and tokens[0] in _SPOKEN_TEENS:
        return f":{_SPOKEN_TEENS[tokens[0]]:02d}"
    if tokens[0] in _SPOKEN_TENS:
        value = _SPOKEN_TENS[tokens[0]]
        if len(tokens) == 2 and tokens[1] in _SPOKEN_ONES:
            value += _SPOKEN_ONES[tokens[1]]
        return f":{value:02d}"
    return ""


def _normalize_spoken_times(text: str) -> str:
    """Convert spoken time phrases (e.g. 'ten AM', 'nine thirty AM', 'noon') to digits."""
    normalized = re.sub(r"\bnoon\b", "12:00 pm", text, flags=re.IGNORECASE)
    normalized = re.sub(r"\bmidnight\b", "12:00 am", normalized, flags=re.IGNORECASE)

    def _replace(match: re.Match[str]) -> str:
        hour_word = match.group("hour").lower()
        hour = _SPOKEN_HOURS[hour_word]
        minutes = _parse_spoken_minutes(match.group("minutes"))
        meridiem = match.group("meridiem").lower().replace(".", "")
        return f"{hour}{minutes} {meridiem}"

    return _SPOKEN_TIME_PATTERN.sub(_replace, normalized)


def extract_slots(message: str) -> dict[str, Any]:
    """Extract common appointment fields without guessing ambiguous values."""

    normalized_message = _normalize_spoken_times(message)
    slots: dict[str, Any] = {}
    date_match = DATE_PATTERN.search(message)
    time_match = TIME_PATTERN.search(normalized_message)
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


def _normalize_phrase(message: str) -> str:
    cleaned = re.sub(r"[^\w\s']", " ", message.lower()).strip()
    return re.sub(r"\s+", " ", cleaned)


def extract_expected_slot(message: str, expected_slot: str | None) -> dict[str, Any]:
    """Extract a standalone follow-up answer for the slot just requested."""
    if not expected_slot:
        return {}

    text = message.strip()
    if not text:
        return {}

    if expected_slot == "patient_name":
        lowered = _normalize_phrase(text)
        non_name_phrases = {
            "yes", "yeah", "yep", "no", "nope", "cancel", "stop",
            "help", "book", "reschedule", "availability", "available",
        }
        if lowered in non_name_phrases or text.endswith("?"):
            return {}
        candidate = text.strip(" .!?,;:")
        if re.fullmatch(r"[A-Za-z][A-Za-z '-]{1,49}", candidate) and len(candidate.split()) <= 5:
            return {"patient_name": candidate}
        return {}

    if expected_slot == "appointment_id":
        candidate = text.strip(" .!?,;:#")
        if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{1,63}", candidate):
            return {"appointment_id": candidate}
        return {}

    if expected_slot == "date":
        match = DATE_PATTERN.search(text)
        if match:
            return {"date": match.group(0).lower()}
        return {}

    if expected_slot == "time":
        match = TIME_PATTERN.search(_normalize_spoken_times(text))
        if match:
            return {"time": match.group(0).lower()}
        return {}

    return {}


def is_affirmative(message: str) -> bool:
    return _normalize_phrase(message) in {
        "yes",
        "yeah",
        "yep",
        "yes please",
        "yes go ahead",
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        "confirm",
        "correct",
        "go ahead",
        "please do",
<<<<<<< HEAD
        "ok",
        "okay",
        "sure",
=======
        "sure",
        "that's right",
        "thats right",
        "absolutely",
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    }


def is_negative(message: str) -> bool:
<<<<<<< HEAD
    return message.lower().strip().rstrip(".!") in {"no", "nope", "cancel", "stop", "don't", "do not", "nevermind"}
=======
    return _normalize_phrase(message) in {
        "no",
        "nope",
        "no thanks",
        "cancel",
        "stop",
        "don't",
        "do not",
    }
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

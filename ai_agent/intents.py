from datetime import date as date_type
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


_MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}

_ORDINAL_DAYS = {
    "first": 1, "1st": 1, "second": 2, "2nd": 2, "third": 3, "3rd": 3,
    "fourth": 4, "4th": 4, "fifth": 5, "5th": 5, "sixth": 6, "6th": 6,
    "seventh": 7, "7th": 7, "eighth": 8, "8th": 8, "ninth": 9, "9th": 9,
    "tenth": 10, "10th": 10, "eleventh": 11, "11th": 11, "twelfth": 12, "12th": 12,
    "thirteenth": 13, "13th": 13, "fourteenth": 14, "14th": 14, "fifteenth": 15, "15th": 15,
    "sixteenth": 16, "16th": 16, "seventeenth": 17, "17th": 17, "eighteenth": 18, "18th": 18,
    "nineteenth": 19, "19th": 19, "twentieth": 20, "20th": 20,
    "twenty first": 21, "twenty-first": 21, "21st": 21,
    "twenty second": 22, "twenty-second": 22, "22nd": 22,
    "twenty third": 23, "twenty-third": 23, "23rd": 23,
    "twenty fourth": 24, "twenty-fourth": 24, "24th": 24,
    "twenty fifth": 25, "twenty-fifth": 25, "25th": 25,
    "twenty sixth": 26, "twenty-sixth": 26, "26th": 26,
    "twenty seventh": 27, "twenty-seventh": 27, "27th": 27,
    "twenty eighth": 28, "twenty-eighth": 28, "28th": 28,
    "twenty ninth": 29, "twenty-ninth": 29, "29th": 29,
    "thirtieth": 30, "30th": 30, "thirty first": 31, "thirty-first": 31, "31st": 31,
}

_DAY_WORD_OR_NUM = (
    r"(?:thirty[\s-]+first|twenty[\s-]+(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth)"
    r"|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth"
    r"|thirteenth|fourteenth|fifteenth|sixteenth|seventeenth|eighteenth|nineteenth|twentieth|thirtieth"
    r"|(?:3[01]|[12]\d|0?[1-9])(?:st|nd|rd|th)?)"
)
_MONTH_NAME = (
    r"(?:january|jan|february|feb|march|mar|april|apr|may|june|jun|"
    r"july|jul|august|aug|september|sept|sep|october|oct|november|nov|december|dec)"
)
_DAY_OF_MONTH_PATTERN = re.compile(
    rf"\b(?P<day>{_DAY_WORD_OR_NUM})\s+(?:of\s+)?(?P<month>{_MONTH_NAME})(?:,?\s+(?P<year>\d{{4}}))?\b",
    re.IGNORECASE,
)
_MONTH_DAY_PATTERN = re.compile(
    rf"\b(?P<month>{_MONTH_NAME})\s+(?P<day>{_DAY_WORD_OR_NUM})(?:,?\s+(?P<year>\d{{4}}))?\b",
    re.IGNORECASE,
)


def _parse_day_number(raw: str) -> int | None:
    cleaned = re.sub(r"[\s-]+", " ", raw.lower().strip())
    if cleaned in _ORDINAL_DAYS:
        return _ORDINAL_DAYS[cleaned]
    digits = re.sub(r"(st|nd|rd|th)$", "", cleaned)
    if digits.isdigit():
        val = int(digits)
        if 1 <= val <= 31:
            return val
    return None


def _resolve_month_day(month_str: str, day_str: str, year_str: str | None) -> str | None:
    month = _MONTHS.get(month_str.lower().strip())
    day = _parse_day_number(day_str)
    if month is None or day is None:
        return None
    today = date_type.today()
    year = int(year_str) if year_str else today.year
    try:
        candidate = date_type(year, month, day)
    except ValueError:
        return None
    if not year_str and candidate < today:
        try:
            candidate = date_type(year + 1, month, day)
        except ValueError:
            return None
    return candidate.isoformat()


def _normalize_spoken_dates(text: str) -> str:
    """Convert spoken month/day expressions (e.g. 'fifth of December', 'December 5th') to YYYY-MM-DD."""
    def _replace(match: re.Match[str]) -> str:
        iso = _resolve_month_day(
            match.group("month"),
            match.group("day"),
            match.group("year"),
        )
        return iso if iso else match.group(0)

    normalized = _DAY_OF_MONTH_PATTERN.sub(_replace, text)
    return _MONTH_DAY_PATTERN.sub(_replace, normalized)


def extract_slots(message: str) -> dict[str, Any]:
    """Extract common appointment fields without guessing ambiguous values."""

    normalized_dates = _normalize_spoken_dates(message)
    normalized_times = _normalize_spoken_times(normalized_dates)
    slots: dict[str, Any] = {}
    date_match = DATE_PATTERN.search(normalized_dates)
    time_match = TIME_PATTERN.search(normalized_times)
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

    name_match = re.search(
        r"\b(?:my name is|my name's|name is|i am|i'm|this is)\s+([A-Za-z][A-Za-z '-]{1,49})",
        message,
        re.IGNORECASE,
    )
    if name_match:
        slots["patient_name"] = name_match.group(1).strip(" .!?,;:")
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
        match = DATE_PATTERN.search(_normalize_spoken_dates(text))
        if match:
            return {"date": match.group(0).lower()}
        return {}

    if expected_slot == "time":
        match = TIME_PATTERN.search(_normalize_spoken_times(text))
        if match:
            return {"time": match.group(0).lower()}
        return {}

    if expected_slot == "service_name":
        lowered = _normalize_phrase(text)
        if lowered in {"yes", "yeah", "yep", "no", "nope", "cancel", "stop"} or text.endswith("?"):
            return {}
        candidate = re.sub(
            r"^(?:i want|i'd like|i would like|for|service is|the service is)\s+",
            "",
            text.strip(" .!?,;:"),
            flags=re.IGNORECASE,
        ).strip(" .!?,;:")
        if candidate and len(candidate) <= 100 and len(candidate.split()) <= 6:
            return {"service_name": candidate}
        return {}

    return {}


def is_affirmative(message: str) -> bool:
    return _normalize_phrase(message) in {
        "yes",
        "yeah",
        "yep",
        "yes please",
        "yes go ahead",
        "confirm",
        "correct",
        "go ahead",
        "please do",
        "sure",
        "that's right",
        "thats right",
        "absolutely",
    }


def is_negative(message: str) -> bool:
    return _normalize_phrase(message) in {
        "no",
        "nope",
        "no thanks",
        "cancel",
        "stop",
        "don't",
        "do not",
    }

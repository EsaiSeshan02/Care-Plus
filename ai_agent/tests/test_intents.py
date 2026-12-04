from datetime import date

from ai_agent.intents import classify_intent, extract_slots, is_greeting, resolve_date_expression
from ai_agent.models import Intent


def test_visiting_hours_question_is_not_classified_as_booking():
    assert classify_intent("What are your clinic visiting hours?") is Intent.GENERAL_ENQUIRY


def test_explicit_visit_booking_remains_a_booking_intent():
    assert classify_intent("I want to book a clinic visit") is Intent.BOOK_APPOINTMENT


def test_emergency_phrases_classify_as_emergency_alert():
    assert classify_intent("My father has severe chest pain and difficulty breathing") is Intent.EMERGENCY_ALERT


def test_doctor_enquiry_and_availability_distinction():
    assert classify_intent("What time does Dr. Arjun Mehta start?") is Intent.DOCTOR_ENQUIRY
    assert classify_intent("Which doctor handles skin problems?") is Intent.DOCTOR_ENQUIRY
    assert classify_intent("Is a cardiologist available tomorrow?") is Intent.CHECK_AVAILABILITY


def test_greeting_and_natural_date_time_extraction():
    assert is_greeting("Hello!") is True
    assert resolve_date_expression("tomorrow", reference_date=date(2026, 12, 1)) == "2026-12-02"
    assert resolve_date_expression("day after tomorrow", reference_date=date(2026, 12, 1)) == "2026-12-03"
    assert resolve_date_expression("next Monday", reference_date=date(2026, 12, 7)) == "2026-12-14"

    slots = extract_slots("Can I see a skin specialist tomorrow after 5 pm? My name is Jordan Lee.")
    assert slots["specialization"] == "Dermatology"
    assert slots["after_time"] == "17:00"
    assert slots["patient_name"] == "Jordan Lee"
    assert "date" in slots

    doc_slots = extract_slots("Check earliest slot with Dr. Arjun Mehta in the evening")
    assert doc_slots["doctor_query"] == "Arjun Mehta"
    assert doc_slots["time_window"] == "evening"
    assert doc_slots["earliest"] is True

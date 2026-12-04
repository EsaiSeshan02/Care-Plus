"""Automated appointment reminder scheduling, lifecycle sync, and honest delivery."""

from __future__ import annotations

import logging
import os
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import Appointment, AppointmentReminder, TimeSlot, User

logger = logging.getLogger(__name__)


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None or dt.utcoffset() is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def is_reminder_provider_configured(channel: str) -> bool:
    """Return True only when real delivery credentials exist for the requested channel."""

    if channel == "in_app":
        return True
    if channel == "email":
        host = os.getenv("CARE_PLUS_SMTP_HOST", "").strip()
        sender = os.getenv("CARE_PLUS_SMTP_FROM", "").strip()
        return bool(host and sender)
    if channel == "sms":
        sid = os.getenv("CARE_PLUS_TWILIO_ACCOUNT_SID", "").strip()
        token = os.getenv("CARE_PLUS_TWILIO_AUTH_TOKEN", "").strip()
        sender = os.getenv("CARE_PLUS_TWILIO_FROM", "").strip()
        return bool(sid and token and sender)
    return False


def schedule_reminders_for_appointment(
    session: Session,
    appointment: Appointment,
) -> list[AppointmentReminder]:
    """Create idempotent reminder record(s) when an appointment is confirmed."""

    if appointment.status != "confirmed":
        return []

    user = appointment.user
    if user is None and appointment.user_id:
        user = session.get(User, appointment.user_id)

    if user is not None and not user.reminder_opt_in:
        return []

    channel = user.reminder_channel if user is not None else "in_app"
    offset_minutes = user.reminder_offset_minutes if user is not None else 1440
    slot = appointment.time_slot or session.get(TimeSlot, appointment.time_slot_id)
    if slot is None:
        return []

    now = datetime.now(timezone.utc)
    slot_start = _as_utc(slot.starts_at)
    remind_at = max(now, slot_start - timedelta(minutes=offset_minutes))

    existing = session.scalar(
        select(AppointmentReminder).where(
            AppointmentReminder.appointment_id == appointment.id,
            AppointmentReminder.offset_minutes == offset_minutes,
            AppointmentReminder.channel == channel,
        )
    )
    if existing is not None:
        existing.remind_at = remind_at
        existing.status = "scheduled"
        existing.error_message = None
        existing.sent_at = None
        existing.provider_configured = is_reminder_provider_configured(channel)
        session.flush()
        return [existing]

    reminder = AppointmentReminder(
        appointment_id=appointment.id,
        user_id=appointment.user_id,
        remind_at=remind_at,
        offset_minutes=offset_minutes,
        channel=channel,
        status="scheduled",
        provider_configured=is_reminder_provider_configured(channel),
    )
    session.add(reminder)
    session.flush()
    return [reminder]


def reschedule_reminders_for_appointment(
    session: Session,
    appointment: Appointment,
) -> list[AppointmentReminder]:
    """Adjust scheduled reminders after an appointment moves to a new slot."""

    slot = appointment.time_slot or session.get(TimeSlot, appointment.time_slot_id)
    if slot is None:
        return []
    now = datetime.now(timezone.utc)
    slot_start = _as_utc(slot.starts_at)

    reminders = list(
        session.scalars(
            select(AppointmentReminder).where(
                AppointmentReminder.appointment_id == appointment.id,
                AppointmentReminder.status.in_(("scheduled", "failed_unconfigured")),
            )
        ).all()
    )
    if not reminders:
        return schedule_reminders_for_appointment(session, appointment)

    for reminder in reminders:
        reminder.remind_at = max(now, slot_start - timedelta(minutes=reminder.offset_minutes))
        reminder.status = "scheduled"
        reminder.sent_at = None
        reminder.error_message = None
        reminder.provider_configured = is_reminder_provider_configured(reminder.channel)
    session.flush()
    return reminders


def cancel_reminders_for_appointment(session: Session, appointment_id: str) -> int:
    """Cancel pending reminders when an appointment is cancelled."""

    reminders = list(
        session.scalars(
            select(AppointmentReminder).where(
                AppointmentReminder.appointment_id == str(appointment_id),
                AppointmentReminder.status.in_(("scheduled", "failed_unconfigured")),
            )
        ).all()
    )
    for reminder in reminders:
        reminder.status = "cancelled"
    session.flush()
    return len(reminders)


def _send_email_reminder(reminder: AppointmentReminder, appointment: Appointment, recipient: str) -> None:
    host = os.environ["CARE_PLUS_SMTP_HOST"].strip()
    port = int(os.getenv("CARE_PLUS_SMTP_PORT", "587"))
    sender = os.environ["CARE_PLUS_SMTP_FROM"].strip()
    username = os.getenv("CARE_PLUS_SMTP_USER", "").strip()
    password = os.getenv("CARE_PLUS_SMTP_PASSWORD", "").strip()

    msg = EmailMessage()
    msg["Subject"] = "Care Plus Appointment Reminder"
    msg["From"] = sender
    msg["To"] = recipient
    slot = appointment.time_slot
    starts = _as_utc(slot.starts_at).strftime("%Y-%m-%d %H:%M UTC") if slot else "upcoming visit"
    msg.set_content(
        f"Hello {appointment.patient_name},\n\n"
        f"This is a reminder for your upcoming Care Plus appointment scheduled at {starts}.\n\n"
        "Thank you,\nCare Plus Clinic"
    )
    with smtplib.SMTP(host, port, timeout=10) as smtp:
        if os.getenv("CARE_PLUS_SMTP_TLS", "true").lower() == "true":
            smtp.starttls()
        if username and password:
            smtp.login(username, password)
        smtp.send_message(msg)


def process_due_reminders(session: Session, now: datetime | None = None) -> dict[str, int]:
    """Process reminders whose remind_at <= now without faking unconfigured deliveries."""

    current_time = _as_utc(now or datetime.now(timezone.utc))
    due = list(
        session.scalars(
            select(AppointmentReminder).where(
                AppointmentReminder.status == "scheduled",
                AppointmentReminder.remind_at <= current_time,
            )
        ).all()
    )

    counts = {"processed": 0, "sent": 0, "cancelled": 0, "failed_unconfigured": 0, "skipped": 0}
    for reminder in due:
        counts["processed"] += 1
        appointment = reminder.appointment or session.get(Appointment, reminder.appointment_id)
        if appointment is None or appointment.status != "confirmed":
            reminder.status = "cancelled"
            counts["cancelled"] += 1
            continue

        if reminder.channel == "in_app":
            reminder.status = "sent"
            reminder.provider_configured = True
            reminder.sent_at = current_time
            counts["sent"] += 1
            continue

        configured = is_reminder_provider_configured(reminder.channel)
        reminder.provider_configured = configured
        if not configured:
            reminder.status = "failed_unconfigured"
            reminder.error_message = (
                f"External {reminder.channel} delivery provider is not configured in server environment."
            )
            counts["failed_unconfigured"] += 1
            continue

        user = reminder.user or (session.get(User, reminder.user_id) if reminder.user_id else None)
        if reminder.channel == "email":
            recipient = user.email if user else None
            if not recipient:
                reminder.status = "skipped"
                reminder.error_message = "Patient record has no email address."
                counts["skipped"] += 1
                continue
            try:
                _send_email_reminder(reminder, appointment, recipient)
                reminder.status = "sent"
                reminder.sent_at = current_time
                counts["sent"] += 1
            except Exception as exc:
                logger.warning("Email reminder delivery failed (%s)", type(exc).__name__)
                reminder.status = "skipped"
                reminder.error_message = f"Email transport failed ({type(exc).__name__})."
                counts["skipped"] += 1
        else:
            # SMS transport hook requires live provider SDK/webhook invocation
            reminder.status = "failed_unconfigured"
            reminder.provider_configured = False
            reminder.error_message = "SMS gateway client dispatch is not enabled in this runtime."
            counts["failed_unconfigured"] += 1

    session.flush()
    return counts

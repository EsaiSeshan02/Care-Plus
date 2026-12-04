"""Clinic knowledge retrieval combining approved database documents and local files."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import ClinicProfile, FAQ, KnowledgeDocument
from knowledge_base import LocalKnowledgeBase, RetrievedChunk


def _clinic_profile_sources(profile: ClinicProfile | None) -> list[tuple[str, str]]:
    if profile is None:
        return []
    lines = [f"Clinic Name: {profile.name}"]
    fields = [
        ("Introduction", profile.introduction),
        ("History", profile.history),
        ("Mission", profile.mission),
        ("Vision", profile.vision),
        ("Philosophy", profile.philosophy),
        ("Address", profile.address),
        ("Phone", profile.phone),
        ("Emergency Contact", profile.emergency_phone),
        ("Email", profile.email),
        ("Opening Hours", profile.opening_hours),
        ("Weekly Holidays", profile.weekly_holidays),
        ("Appointment Procedure", profile.appointment_procedure),
        ("Appointment Policy", profile.appointment_policy),
        ("Cancellation Policy", profile.cancellation_policy),
        ("Rescheduling Policy", profile.rescheduling_policy),
        ("Registration Requirements", profile.registration_requirements),
        ("Payment Information", profile.payment_info),
    ]
    for label, value in fields:
        if value:
            lines.append(f"{label}: {value}")
    if profile.facilities:
        facility_names = [
            item.get("title", str(item)) if isinstance(item, dict) else str(item)
            for item in profile.facilities
        ]
        lines.append("Facilities: " + ", ".join(facility_names))
    return [("clinic-profile.md", "\n".join(lines))]


def build_clinic_knowledge_base(session: Session) -> LocalKnowledgeBase | None:
    """Build a read-only BM25 index from approved DB docs, FAQs, profile, and optional KB directory."""

    sources: list[tuple[str, str]] = []

    docs = session.scalars(
        select(KnowledgeDocument).where(
            KnowledgeDocument.is_approved.is_(True),
            KnowledgeDocument.is_active.is_(True),
        )
    ).all()
    for doc in docs:
        sources.append((doc.source_key, f"{doc.title}\n{doc.content}"))

    faqs = session.scalars(
        select(FAQ).where(FAQ.is_active.is_(True)).order_by(FAQ.display_order)
    ).all()
    if faqs:
        faq_text = "\n\n".join(f"Q: {faq.question}\nA: {faq.answer}" for faq in faqs)
        sources.append(("clinic-faqs.md", faq_text))

    profile = session.scalar(select(ClinicProfile).limit(1))
    sources.extend(_clinic_profile_sources(profile))

    kb_dir = os.getenv("CARE_PLUS_KB_DIRECTORY", "").strip()
    if kb_dir:
        file_kb = LocalKnowledgeBase.from_directory(Path(kb_dir))
        for chunk in file_kb._chunks:
            sources.append((chunk.source, chunk.text))

    if not sources:
        return None
    return LocalKnowledgeBase.from_sources(sources)


def search_clinic_knowledge(session: Session, query: str, *, limit: int = 3) -> list[dict[str, Any]]:
    kb = build_clinic_knowledge_base(session)
    if kb is None:
        return []
    chunks: list[RetrievedChunk] = kb.search(query, limit=limit)
    return [
        {"source": chunk.source, "text": chunk.text, "score": round(chunk.score, 4)}
        for chunk in chunks
    ]

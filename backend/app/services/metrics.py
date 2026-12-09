from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import Event, Organization

RISK_EVENT_TYPES = {
    "sanction_listed",
    "regulatory_action",
    "judicial_proceeding",
    "judicial_decision",
}


def organization_metrics(db: Session, organization_id) -> dict:
    events = db.scalars(
        select(Event).where(Event.organization_id == organization_id)
    ).all()

    seen = set()
    unique_events = []

    for event in events:
        # Dedoublonnage multi-pays : une activite IATI = un evenement unique
        key = event.external_id or str(event.id)

        if key in seen:
            continue

        seen.add(key)
        unique_events.append(event)

    documented = [
        event
        for event in unique_events
        if event.amount is not None and event.amount > 0
    ]

    return {
        "unique_activities": len(unique_events),
        "activities_with_published_amount": len(documented),
        "traceability_index": (
            round(len(documented) / len(unique_events) * 100)
            if unique_events
            else 0
        ),
        "active_risk_signals": len(
            [event for event in unique_events if event.event_type in RISK_EVENT_TYPES]
        ),
    }


def global_stats(db: Session) -> dict:
    return {
        "organizations": db.scalar(select(func.count(Organization.id))) or 0,
        "events": db.scalar(select(func.count(Event.id))) or 0,
        "pending_review": db.scalar(
            select(func.count(Event.id)).where(Event.status == "pending_review")
        ) or 0,
    }

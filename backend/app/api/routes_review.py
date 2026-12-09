from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_role
from app.db import get_db
from app.models import Event, EventVersion, Source
from app.schemas import ReviewDecision

router = APIRouter(prefix="/review", tags=["review"])


@router.get("/queue")
def review_queue(
    db: Session = Depends(get_db),
    role: str = Depends(require_role("viewer")),
):
    events = db.scalars(
        select(Event).where(
            Event.status.in_(["pending_review", "disputed"])
        )
    ).all()

    results = []

    for event in events:
        source = db.get(Source, event.source_id)

        results.append(
            {
                "id": str(event.id),
                "title": event.title,
                "event_type": event.event_type,
                "external_id": event.external_id,
                "amount": float(event.amount) if event.amount is not None else None,
                "currency": event.currency,
                "amount_status": event.amount_status,
                "country_code": event.country_code,
                "status": event.status,
                "verification_status": event.verification_status,
                "confidence": float(event.confidence),
                "source_url": source.url,
            }
        )

    return results


@router.get("/events/{event_id}")
def review_event(
    event_id: str,
    db: Session = Depends(get_db),
    role: str = Depends(require_role("viewer")),
):
    event = db.get(Event, event_id)

    if not event:
        raise HTTPException(status_code=404, detail="Événement introuvable")

    source = db.get(Source, event.source_id)

    return {
        "id": str(event.id),
        "title": event.title,
        "event_type": event.event_type,
        "external_id": event.external_id,
        "amount": float(event.amount) if event.amount is not None else None,
        "currency": event.currency,
        "amount_status": event.amount_status,
        "country_code": event.country_code,
        "sector": event.sector,
        "status": event.status,
        "verification_status": event.verification_status,
        "confidence": float(event.confidence),
        "raw_payload": event.raw_payload,
        "source": {
            "source_type": source.source_type,
            "publisher": source.publisher,
            "title": source.title,
            "url": source.url,
            "accessed_at": source.accessed_at.isoformat(),
            "reliability": source.reliability,
        },
    }


@router.post("/events/{event_id}/decision")
def review_decision(
    event_id: str,
    payload: ReviewDecision,
    db: Session = Depends(get_db),
    role: str = Depends(require_role("editor")),
):
    # Regle produit 8 : aucune publication automatique d'un signal negatif.
    event = db.get(Event, event_id)

    if not event:
        raise HTTPException(status_code=404, detail="Événement introuvable")

    if not payload.reason.strip():
        raise HTTPException(status_code=400, detail="Motif obligatoire")

    before = {
        "status": event.status,
        "verification_status": event.verification_status,
        "amount": float(event.amount) if event.amount is not None else None,
        "amount_status": event.amount_status,
        "organization_id": str(event.organization_id) if event.organization_id else None,
    }

    if payload.decision == "approve":
        event.status = "published"
        event.verification_status = "verified"

    elif payload.decision == "reject":
        event.status = "rejected"
        event.verification_status = "unverified"

    elif payload.decision == "request_changes":
        event.status = "pending_review"
        event.verification_status = "partially_verified"

    elif payload.decision == "mark_disputed":
        event.status = "disputed"
        event.verification_status = "contradicted"

    else:
        raise HTTPException(status_code=400, detail="Décision inconnue")

    if payload.amount is not None:
        # Regle produit 4 : un montant saisi a 0 ou negatif = "non publié".
        event.amount = payload.amount if payload.amount > 0 else None
        event.amount_status = (
            "published" if payload.amount > 0 else "not_published"
        )

    if payload.organization_id:
        event.organization_id = payload.organization_id

    version_number = (
        db.query(EventVersion)
        .filter_by(event_id=event.id)
        .count()
    ) + 1

    # Regle produit 7 : toute decision editoriale cree une version historique.
    db.add(
        EventVersion(
            event_id=event.id,
            version=version_number,
            payload={"before": before, "decision": payload.decision},
            changed_by=role,
            change_reason=payload.reason,
        )
    )

    db.commit()

    return {
        "id": str(event.id),
        "status": event.status,
        "verification_status": event.verification_status,
    }

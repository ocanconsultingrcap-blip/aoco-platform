from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Event, Organization, Source
from app.services.metrics import global_stats, organization_metrics

router = APIRouter()

# L'interface publique n'affiche jamais les evenements en attente, rejetes ou contestes.
PUBLIC_STATUSES = ("published",)


@router.get("/health")
def health():
    return {"status": "ok", "service": "aoco-api"}


@router.get("/collections")
def list_collections(db: Session = Depends(get_db)):
    """Preuve de vie : les dernieres collectes automatiques.

    Montre que la veille tourne, meme entre deux nouvelles publications
    des bailleurs (records_created peut rester a 0 plusieurs jours).
    """
    from app.models import CollectionRun

    runs = db.scalars(
        select(CollectionRun).order_by(CollectionRun.started_at.desc()).limit(30)
    ).all()

    return [
        {
            "started_at": run.started_at.isoformat(),
            "finished_at": run.finished_at.isoformat() if run.finished_at else None,
            "source_type": run.source_type,
            "country_code": run.country_code,
            "status": run.status,
            "records_fetched": run.records_fetched,
            "records_created": run.records_created,
            "records_updated": run.records_updated,
        }
        for run in runs
    ]


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    return global_stats(db)


@router.get("/organizations")
def list_organizations(db: Session = Depends(get_db)):
    organizations = db.scalars(select(Organization)).all()

    return [
        {
            "id": str(organization.id),
            "slug": organization.slug,
            "display_name": organization.display_name,
            "sector": organization.sector,
            "metrics": organization_metrics(db, organization.id),
        }
        for organization in organizations
    ]


@router.get("/organizations/{slug}")
def get_organization(slug: str, db: Session = Depends(get_db)):
    organization = db.scalar(
        select(Organization).where(Organization.slug == slug)
    )

    if not organization:
        raise HTTPException(status_code=404, detail="Organisation introuvable")

    return {
        "id": str(organization.id),
        "slug": organization.slug,
        "display_name": organization.display_name,
        "sector": organization.sector,
        "metrics": organization_metrics(db, organization.id),
    }


@router.get("/events")
def list_events(
    country: str | None = Query(None),
    event_type: str | None = Query(None),
    limit: int = Query(100, le=500),
    db: Session = Depends(get_db),
):
    # Par defaut : uniquement les evenements publies (regle produit 11).
    query = select(Event).where(Event.status.in_(PUBLIC_STATUSES)).limit(limit)

    if country:
        query = query.where(Event.country_code == country.upper())

    if event_type:
        query = query.where(Event.event_type == event_type)

    events = db.scalars(query).all()

    results = []

    for event in events:
        source = db.get(Source, event.source_id)

        results.append(
            {
                "id": str(event.id),
                "event_type": event.event_type,
                "title": event.title,
                "amount": float(event.amount) if event.amount is not None else None,
                "currency": event.currency,
                "amount_status": event.amount_status,
                "country_code": event.country_code,
                "sector": event.sector,
                "status": event.status,
                "verification_status": event.verification_status,
                "source": {
                    "publisher": source.publisher,
                    "url": source.url,
                    "accessed_at": source.accessed_at.isoformat(),
                    "reliability": source.reliability,
                },
            }
        )

    return results

"""Collecteur IATI quotidien.

- Interroge le registre IATI (d-portal) par pays.
- Deduplique sur l'identifiant IATI GLOBAL (pas par pays) :
  une activite multi-pays est une seule entite avec des allocations.
- Montant absent ou zero => amount_status = not_published (jamais 0).
- Nouvelle activite sans organisation reconnue => pending_review.
"""
import argparse
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import httpx
from sqlalchemy import select

from app.config import settings
from app.db import SessionLocal
from app.models import (
    CollectionRun, Event, EventCountryAllocation, Organization, Source,
)
from app.services.matching import match_organization
from app.services.normalization import amount_status, clean_iati_id

COUNTRIES = ["BJ", "TG", "SN", "CI", "BF"]


def fetch_activities(country_code: str) -> list[dict]:
    """Recupere les activites IATI d'un pays (format XML d-portal)."""
    response = httpx.get(
        settings.iati_api_url,
        params={"aid": country_code, "format": "xml"},
        headers={"User-Agent": settings.collection_user_agent},
        timeout=60.0,
    )
    response.raise_for_status()

    activities = []
    root = ET.fromstring(response.text)

    for activity in root.iter("iati-activity"):
        iati_identifier = activity.findtext("iati-identifier") or ""
        title_el = activity.find("title")
        title = (title_el.findtext("narrative") if title_el is not None else "") or ""

        value = None
        currency = None
        for transaction in activity.iter("transaction"):
            value_el = transaction.find("transaction/value")
            if value_el is not None and value_el.text:
                try:
                    value = float(re.sub(r"[^\d.]", "", value_el.text))
                    currency = value_el.get("currency") or "USD"
                except ValueError:
                    pass

        activities.append({
            "iati_id": clean_iati_id(iati_identifier),
            "title": title.strip(),
            "amount": value,
            "currency": currency,
            "country_code": country_code,
        })

    return activities


def run(country_code: str):
    db = SessionLocal()
    collection_run = CollectionRun(source_type="iati", country_code=country_code)
    db.add(collection_run)
    db.commit()

    created = updated = rejected = 0

    try:
        records = fetch_activities(country_code)

        organizations = [
            {
                "id": str(o.id),
                "display_name": o.display_name,
                "iati_ids": list((o.iati_publisher_ids or {}).get("ids", [])),
                "aliases": [a.alias for a in o.aliases],
            }
            for o in db.scalars(select(Organization)).all()
        ]

        for record in records:
            external_id = record["iati_id"]

            if not external_id:
                rejected += 1
                continue

            existing = db.scalar(
                select(Event).where(Event.external_id == external_id)
            )

            if existing:
                # Dedoublonnage global : presence geographique supplementaire
                known = db.scalar(
                    select(EventCountryAllocation).where(
                        EventCountryAllocation.event_id == existing.id,
                        EventCountryAllocation.country_code == country_code,
                    )
                )
                if not known:
                    db.add(EventCountryAllocation(
                        event_id=existing.id,
                        country_code=country_code,
                        allocation_method="iati_activity",
                    ))
                updated += 1
                continue

            match = match_organization(record["title"], external_id, organizations)

            if match["requires_review"] and match["organization_id"] is None:
                rejected += 1

            source = Source(
                source_type="iati",
                publisher="IATI Registry",
                title=record["title"],
                url="https://d-portal.org/ctrack.html?view=activity&aid=" + external_id,
                reliability="primary",
            )
            db.add(source)
            db.flush()

            event = Event(
                event_type="financing_received",
                external_id=external_id,
                title=record["title"],
                amount=record["amount"],
                currency=record["currency"],
                amount_status=amount_status(record["amount"]),
                country_code=country_code,
                status=(
                    "published" if not match["requires_review"] else "pending_review"
                ),
                verification_status=(
                    "verified" if not match["requires_review"] else "unverified"
                ),
                confidence=match["score"],
                source_id=source.id,
                organization_id=match["organization_id"],
                raw_payload=record,
            )
            db.add(event)
            db.flush()

            db.add(EventCountryAllocation(
                event_id=event.id,
                country_code=country_code,
                allocation_method="iati_activity",
            ))
            created += 1

        collection_run.status = "success"
        collection_run.records_fetched = len(records)
        collection_run.records_created = created
        collection_run.records_updated = updated
        collection_run.records_rejected = rejected

    except Exception as error:
        collection_run.status = "failed"
        collection_run.error_message = str(error)

    finally:
        collection_run.finished_at = datetime.now(timezone.utc)
        db.commit()
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--country", required=True, choices=COUNTRIES)
    arguments = parser.parse_args()
    run(arguments.country)

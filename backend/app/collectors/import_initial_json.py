import argparse
import json

from app.db import SessionLocal
from app.models import Event, EventCountryAllocation, Organization, Source
from app.services.normalization import amount_status, clean_iati_id

# Correspondance code court du registre initial -> nom complet
NOMS = {
    "FAO": "Food and Agriculture Organization (FAO)",
    "PC": "U.S. Peace Corps",
    "CGI": "CGIAR",
    "GG": "GlobalGiving",
    "RVO": "Netherlands Enterprise Agency (RVO)",
    "USA": "U.S. Agency for International Development (USAID)",
    "AID": "AidData",
    "UNW": "UN Women",
    "SWE": "Sida (Suède)",
    "DNK": "Danida (Danemark, MFA)",
    "NRD": "Norad",
    "GATES": "Fondation Gates",
    "CAN": "Affaires mondiales Canada",
    "BEL": "Enabel (Belgique)",
    "DEU": "Allemagne (MAE fédéral)",
    "NLD": "Pays-Bas (MAE)",
    "UNICEF": "UNICEF",
}


def get_or_create_organization(db, code: str):
    slug = code.lower()
    organization = db.query(Organization).filter_by(slug=slug).first()

    if not organization:
        organization = Organization(
            slug=slug,
            display_name=NOMS.get(code, code),
        )

        db.add(organization)
        db.flush()

    return organization


def run(json_path: str):
    """Import du registre initial.

    Regle produit 5 : les activites multi-pays (meme identifiant IATI collecte
    dans plusieurs pays) sont dedoublees. Un evenement existant recoit une
    allocation geographique supplementaire au lieu de creer un doublon.
    """
    db = SessionLocal()

    with open(json_path, encoding="utf-8") as file:
        records = json.load(file)

    created = 0
    allocations = 0

    for record in records:
        external_id = clean_iati_id(record["c"])
        organization = get_or_create_organization(db, record["o"])

        existing = db.query(Event).filter_by(external_id=external_id).first()

        if existing:
            # Presence geographique supplementaire pour une activite connue
            if record.get("p") and record["p"] != existing.country_code:
                deja = db.query(EventCountryAllocation).filter_by(
                    event_id=existing.id,
                    country_code=record["p"],
                ).first()
                if not deja:
                    db.add(EventCountryAllocation(
                        event_id=existing.id,
                        country_code=record["p"],
                        allocation_method="unknown",
                    ))
                    allocations += 1
            continue

        source = Source(
            source_type="iati",
            publisher="IATI",
            title=record["t"],
            url=(
                "https://d-portal.org/ctrack.html?view=activity&aid="
                + external_id
            ),
            reliability="primary",
        )

        db.add(source)
        db.flush()

        # Regle produit 4 : m = 0 dans le registre signifie "montant non publié".
        amount = record.get("m") or None

        event = Event(
            event_type="financing_received",
            external_id=external_id,
            title=record["t"],
            amount=amount,
            currency="USD" if amount else None,
            amount_status=amount_status(amount),
            country_code=record.get("p"),
            status="published",
            verification_status=("verified" if amount else "partially_verified"),
            confidence=1.00 if amount else 0.70,
            source_id=source.id,
            organization_id=organization.id,
            raw_payload=record,
        )

        db.add(event)
        db.flush()
        created += 1

    db.commit()
    print(
        f"Import termine : {created} evenements crees, "
        f"{allocations} allocations multi-pays ajoutees."
    )
    db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("json_path")
    arguments = parser.parse_args()
    run(arguments.json_path)

from app.services.metrics import organization_metrics


def test_indice_de_tracabilite_ignore_les_doublons_multi_pays(db_session, seed):
    # Doublon multi-pays : meme external_id, autre pays, autre ligne.
    from app.models import Event

    doublon = Event(
        event_type="financing", external_id="XI-IATI-fao-001",
        title="Appui agricole (CI)", amount=1500000, currency="USD",
        amount_status="published", country_code="CI",
        status="published", source_id=seed["source"].id,
        organization_id=seed["org"].id,
    )
    db_session.add(doublon)
    db_session.commit()

    metrics = organization_metrics(db_session, seed["org"].id)

    # 3 evenements uniques (le doublon CI est ignore), 2 avec montant publie.
    assert metrics["unique_activities"] == 3
    assert metrics["activities_with_published_amount"] == 2
    assert metrics["traceability_index"] == 67


def test_aucun_evenement_indice_zero(db_session):
    from app.models import Organization

    org = Organization(slug="vide", display_name="Org vide")
    db_session.add(org)
    db_session.commit()
    metrics = organization_metrics(db_session, org.id)
    assert metrics["traceability_index"] == 0
    assert metrics["unique_activities"] == 0

def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_evenements_publics_seulement(client, seed):
    response = client.get("/api/events")
    titles = [event["title"] for event in response.json()]

    assert "Nouvelle activite en revue" not in titles  # pending_review jamais public
    assert len(titles) == 2


def test_filtre_pays(client, seed):
    response = client.get("/api/events", params={"country": "BJ"})
    events = response.json()
    assert len(events) == 1
    assert events[0]["amount"] == 1500000.0


def test_montant_manquant_expose_not_published(client, seed):
    response = client.get("/api/events", params={"country": "SN"})
    event = response.json()[0]
    assert event["amount"] is None
    assert event["amount_status"] == "not_published"


def test_stats(client, seed):
    data = client.get("/api/stats").json()
    assert data["events"] == 3
    assert data["pending_review"] == 1
    assert data["organizations"] == 1


def test_organisation_404(client):
    assert client.get("/api/organizations/inconnue").status_code == 404

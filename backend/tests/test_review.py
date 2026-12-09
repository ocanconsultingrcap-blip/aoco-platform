EDITOR = {"X-AOCO-Token": "test-editor"}
VIEWER = {"X-AOCO-Token": "test-viewer"}


def test_queue_refusee_sans_jeton(client, seed):
    assert client.get("/api/review/queue").status_code == 401


def test_viewer_peut_lire_mais_pas_decider(client, seed):
    queue = client.get("/api/review/queue", headers=VIEWER).json()
    assert len(queue) == 1
    assert queue[0]["status"] == "pending_review"

    event_id = queue[0]["id"]
    decision = client.post(
        f"/api/review/events/{event_id}/decision",
        headers=VIEWER,
        json={"decision": "approve", "reason": "test"},
    )
    assert decision.status_code == 401


def test_approbation_publie_et_versionne(client, seed):
    event = seed["events"][1]
    response = client.post(
        f"/api/review/events/{event.id}/decision",
        headers=EDITOR,
        json={"decision": "approve", "reason": "Source primaire verifiee"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "published"

    # L'evenement approuve est desormais public.
    public_titles = [e["title"] for e in client.get("/api/events").json()]
    assert "Nouvelle activite en revue" in public_titles

    detail = client.get(f"/api/review/events/{event.id}", headers=VIEWER).json()
    assert detail["verification_status"] == "verified"


def test_rejet_ne_rend_jamais_public(client, seed):
    event = seed["events"][1]
    response = client.post(
        f"/api/review/events/{event.id}/decision",
        headers=EDITOR,
        json={"decision": "reject", "reason": "Source insuffisante"},
    )
    assert response.json()["status"] == "rejected"
    titles = [e["title"] for e in client.get("/api/events").json()]
    assert "Nouvelle activite en revue" not in titles


def test_montant_zero_devient_non_publie(client, seed):
    event = seed["events"][1]
    response = client.post(
        f"/api/review/events/{event.id}/decision",
        headers=EDITOR,
        json={"decision": "approve", "reason": "Montant saisi a 0", "amount": 0},
    )
    assert response.status_code == 200
    detail = client.get(f"/api/review/events/{event.id}", headers=VIEWER).json()
    assert detail["amount"] is None
    assert detail["amount_status"] == "not_published"


def test_motif_obligatoire(client, seed):
    event = seed["events"][1]
    response = client.post(
        f"/api/review/events/{event.id}/decision",
        headers=EDITOR,
        json={"decision": "approve", "reason": "   "},
    )
    assert response.status_code == 400

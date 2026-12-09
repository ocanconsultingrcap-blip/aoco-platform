from app.services.matching import match_organization, token_similarity


def test_identifiant_iati_exact_est_rapprochement_automatique():
    orgs = [{"id": "o1", "iati_ids": ["XI-IATI-FAO"], "display_name": "FAO", "aliases": []}]
    result = match_organization("Organisation inconnue", "XI-IATI-FAO", orgs)
    assert result["organization_id"] == "o1"
    assert result["method"] == "iati_identifier_exact"
    assert result["requires_review"] is False


def test_similarite_de_nom_seule_exige_une_revue_humaine():
    orgs = [{"id": "o2", "iati_ids": [], "display_name": "Food and Agriculture Organization", "aliases": ["FAO"]}]
    result = match_organization("Food and Agriculture Organization", None, orgs)
    assert result["organization_id"] == "o2"
    assert result["requires_review"] is True


def test_aucune_correspondance_renvoie_none_et_revue():
    orgs = [{"id": "o3", "iati_ids": [], "display_name": "USAID", "aliases": []}]
    result = match_organization("Banque Commerciale du Sahel", None, orgs)
    assert result["organization_id"] is None
    assert result["requires_review"] is True


def test_jaccard():
    assert token_similarity("USAID Sénégal", "usaid senegal") == 1.0
    assert token_similarity("FAO", "Banque mondiale") == 0.0

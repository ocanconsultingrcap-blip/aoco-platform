from app.services.normalization import amount_status, clean_iati_id, normalize_name


def test_normalize_name_enleve_formes_juridiques_et_accents():
    assert normalize_name("Food and Agriculture Organization (FAO) S.A.") == \
        "food and agriculture organization fao"
    assert normalize_name("Caisse Française de Développement ONG") == \
        "caisse francaise de developpement"


def test_normalize_name_vide():
    assert normalize_name(None) == ""
    assert normalize_name("") == ""


def test_clean_iati_id_supprime_prefixe_et_code_pays():
    assert clean_iati_id("IATI:XI-IATI-UNDP-123@TG") == "XI-IATI-UNDP-123"
    assert clean_iati_id("XI-IATI-UNDP-123") == "XI-IATI-UNDP-123"
    assert clean_iati_id(None) == ""


def test_montant_manquant_n_est_jamais_zero():
    assert amount_status(None) == "not_published"
    assert amount_status(0) == "not_published"
    assert amount_status(1500000) == "published"

import re
import unicodedata

LEGAL_FORMS = {
    "sarl", "sa", "sasu", "sarlu", "eurl", "ong", "asbl", "coop",
    "gmbh", "ltd", "llc", "inc", "plc", "spa", "sc",
}


def normalize_name(value: str | None) -> str:
    if not value:
        return ""

    value = unicodedata.normalize("NFKD", value)
    value = "".join(c for c in value if not unicodedata.combining(c))
    value = value.lower()
    value = re.sub(r"[^a-z0-9 ]+", " ", value)

    tokens = [token for token in value.split() if token not in LEGAL_FORMS]
    return " ".join(tokens)


def clean_iati_id(value: str | None) -> str:
    if not value:
        return ""

    return value.replace("IATI:", "").split("@")[0].strip()


def amount_status(amount) -> str:
    # Regle non negociable : un montant manquant n'est jamais un montant de 0.
    if amount is None or amount <= 0:
        return "not_published"

    return "published"

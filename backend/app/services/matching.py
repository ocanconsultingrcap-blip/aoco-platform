from app.services.normalization import normalize_name


def token_similarity(a: str, b: str) -> float:
    tokens_a = set(normalize_name(a).split())
    tokens_b = set(normalize_name(b).split())

    if not tokens_a or not tokens_b:
        return 0.0

    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


def match_organization(
    candidate_name: str,
    candidate_iati_id: str | None,
    organizations: list[dict],
) -> dict:
    """Rapprochement conservateur.

    Un identifiant IATI exact permet un rapprochement automatique.
    Une similarite de nom seule ne permet jamais une publication automatique :
    le rapprochement reste en revue humaine avant toute fusion.
    """

    best = {
        "organization_id": None,
        "score": 0.0,
        "method": "none",
        "requires_review": True,
    }

    for organization in organizations:
        if (
            candidate_iati_id
            and candidate_iati_id in (organization.get("iati_ids") or [])
        ):
            return {
                "organization_id": organization["id"],
                "score": 1.0,
                "method": "iati_identifier_exact",
                "requires_review": False,
            }

        name_score = token_similarity(
            candidate_name,
            organization.get("display_name", ""),
        )

        alias_scores = [
            token_similarity(candidate_name, alias)
            for alias in (organization.get("aliases") or [])
        ]

        score = max([name_score, *alias_scores, 0.0])

        if score > best["score"]:
            best = {
                "organization_id": organization["id"],
                "score": score,
                "method": "name_similarity",
                "requires_review": True,
            }

    return best

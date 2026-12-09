"""Authentification minimale par jeton pour la revue editoriale.

Chaque jeton appartient a un role : admin > editor > viewer.
Le jeton est transmis dans l'en-tete X-AOCO-Token.
Les roles et leurs jetons sont configures via les variables
AOCO_ADMIN_TOKENS / AOCO_EDITOR_TOKENS / AOCO_VIEWER_TOKENS.
"""
from fastapi import Header, HTTPException, status

from app.config import settings

ROLE_LEVEL = {"viewer": 1, "editor": 2, "admin": 3}


def _tokens(env_value: str) -> set[str]:
    return {t.strip() for t in (env_value or "").split(",") if t.strip()}


def _all_tokens() -> dict[str, str]:
    mapping: dict[str, str] = {}
    for role in ("viewer", "editor", "admin"):
        env = {"viewer": settings.viewer_tokens,
               "editor": settings.editor_tokens,
               "admin": settings.admin_tokens}[role]
        for token in _tokens(env):
            mapping[token] = role
    return mapping


def require_role(minimum: str = "viewer"):
    def dependency(x_aoco_token: str | None = Header(default=None)) -> str:
        role = _all_tokens().get(x_aoco_token or "")
        if not role or ROLE_LEVEL[role] < ROLE_LEVEL[minimum]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Jeton manquant, invalide ou droits insuffisants",
            )
        return role

    return dependency

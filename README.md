# AOCO — African Organizational Credibility Observatory

Plateforme de documentation des faits publics sur les organisations actives
en Afrique de l'Ouest (Bénin, Togo, Sénégal, Côte d'Ivoire, Burkina Faso).

- **Pas de score de crédibilité** : des faits sourcés, un indice de traçabilité documentaire.
- **Pas de publication automatique de négatif** : tout passe par la revue éditoriale.
- **Montant manquant ≠ 0** : statut explicite « montant non publié ».
- **Dédoublonnage multi-pays** : une activité IATI = une entité, répartie par allocations.
- **Historique complet** : chaque correction est versionnée (`event_versions`).

## Architecture

```
aoco-platform/
├── backend/            # API FastAPI + collecteur IATI
│   ├── app/            # main, config, db, models, schemas, auth
│   │   ├── api/        # routes publiques + revue editoriale
│   │   ├── services/   # normalisation, matching, metrics
│   │   └── collectors/ # iati_collector.py, import_initial_json.py
│   ├── migrations/001_init.sql
│   └── tests/
├── frontend/           # Console React (AOCO-Console.tsx) + ReviewConsole.tsx
├── data/aoco-evenements.json   # 301 événements initiaux / 17 organisations
├── docs/METHODOLOGIE-PUBLIQUE.md
├── docs/DEPLOIEMENT.md
└── .github/workflows/collecte-quotidienne.yml
```

## Démarrage rapide (Docker)

```bash
cp .env.example .env
# éditez .env : mots de passe et jetons
docker compose up -d db
docker compose exec -T db psql -U aoco -d aoco < backend/migrations/001_init.sql
docker compose build api && docker compose up -d api
# import initial du registre (301 événements)
docker compose exec api python import_initial_json.py /data/aoco-evenements.json
```

Vérifications : `curl http://localhost:8000/api/health`,
`curl http://localhost:8000/api/stats`, http://localhost:8000/docs

## Démarrage sans Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
export DATABASE_URL="postgresql+psycopg://aoco:aoco@localhost:5432/aoco"
psql "postgresql://aoco:aoco@localhost:5432/aoco" < backend/migrations/001_init.sql
uvicorn app.main:app --app-dir backend --reload
python backend/import_initial_json.py data/aoco-evenements.json
```

## Tests

```bash
cd backend && pytest
```

## Collecte quotidienne IATI

```bash
python -m app.collectors.iati_collector --country BJ   # depuis backend/
```

Le collecteur déduplique sur l'identifiant IATI global : une activité déjà
présente est mise à jour, jamais dupliquée. Les nouvelles activités sans
organisation reconnue partent en `pending_review`.

Le workflow GitHub Actions (`.github/workflows/collecte-quotidienne.yml`)
exécute la collecte chaque jour à 6h30 UTC (secret : `AOCO_DATABASE_URL`).

## Revue éditoriale

Routes sous `/api/review/*` (jeton `X-AOCO-Token`, rôle `editor` pour décider) :

- `GET /api/review/queue` — événements `pending_review`
- `GET /api/review/events/{id}` — détail + historique des versions
- `POST /api/review/events/{id}/decision` — approve / reject / request_changes / mark_disputed (versionnage automatique, motif obligatoire)

Console : `frontend/ReviewConsole.tsx`.

## Règles du domaine (non négociables)

Voir `docs/METHODOLOGIE-PUBLIQUE.md`.

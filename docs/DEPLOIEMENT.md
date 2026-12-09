# Déploiement AOCO

## Base PostgreSQL (Supabase ou Neon — niveaux gratuits)

1. Créer un projet sur https://supabase.com ou https://neon.tech.
2. Copier l'URL de connexion, format :
   `postgresql+psycopg://user:pass@host:5432/dbname`
3. Exécuter `backend/migrations/001_init.sql` (éditeur SQL Supabase, ou psql).

## API (Railway ou Render — niveaux gratuits)

1. Pousser le dépôt sur GitHub.
2. Railway : « New Project → Deploy from GitHub repo », racine `backend/`.
   - Build : `pip install -r requirements.txt`
   - Start : `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Variables d'environnement :
   - `DATABASE_URL` (URL Supabase/Neon)
   - `AOCO_ADMIN_TOKENS`, `AOCO_EDITOR_TOKENS`, `AOCO_VIEWER_TOKENS`
4. Import initial : `python import_initial_json.py /data/aoco-evenements.json`.

## Console (Vercel)

1. Suivre `frontend/INTEGRATION-CONSOLE.md`.
2. Pousser le projet console sur GitHub, l'importer dans Vercel.
3. Variable `NEXT_PUBLIC_AOCO_API_URL` = URL Railway publique.
4. Protéger `/review` par authentification (NextAuth) ; le jeton API reste
   côté serveur ou saisi par l'éditeur.

## Collecte quotidienne

GitHub Actions (`.github/workflows/collecte-quotidienne.yml`) avec le secret
`AOCO_DATABASE_URL`. Elle tourne sur les serveurs de GitHub sans coût, sans
serveur personnel à maintenir.

## Sauvegardes

- Supabase/Neon : activer les sauvegardes automatiques disponibles sur le plan.
- Export hebdomadaire de sécurité :
  `pg_dump "$DATABASE_URL" > backup-$(date +%F).sql`
- L'historique complet vit dans `event_versions` et `audit_log` : ne jamais
  purger ces tables.

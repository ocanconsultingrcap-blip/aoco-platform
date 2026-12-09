# Intégration de la console AOCO (Next.js)

Les fichiers `AOCO-Console.tsx`, `ReviewConsole.tsx` et `api-client.ts` sont
prêts à intégrer dans une application Next.js (App Router).

## 1. Créer l'application

```bash
npx create-next-app@latest aoco-console --typescript --app
cd aoco-console
```

## 2. Copier les composants

```bash
cp /chemin/vers/aoco-platform/frontend/api-client.ts       ./src/lib/api-client.ts
cp /chemin/vers/aoco-platform/frontend/AOCO-Console.tsx    ./src/app/page.tsx
cp /chemin/vers/aoco-platform/frontend/ReviewConsole.tsx   ./src/app/review/page.tsx
```

## 3. Variables d'environnement

`.env.local` :

```
NEXT_PUBLIC_AOCO_API_URL=https://votre-api.up.railway.app/api
```

## 4. Lancer

```bash
npm run dev
```

- `/` : console publique (événements publiés, organisations, indice de traçabilité)
- `/review` : console de revue (jeton éditorial requis)

## 5. Production (Vercel)

1. Pousser le projet sur GitHub.
2. L'importer dans Vercel, ajouter la variable `NEXT_PUBLIC_AOCO_API_URL`.
3. Déployer.
4. Protéger `/review` par authentification (NextAuth ou Vercel protection) :
   le jeton API éditorial ne doit jamais être exposé publiquement.

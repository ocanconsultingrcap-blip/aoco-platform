# Méthodologie publique AOCO

AOCO (*African Organizational Credibility Observatory*) documente des faits
publics sur les organisations actives en Afrique de l'Ouest. Ce document
décrit publiquement comment chaque fait entre dans la base.

## Ce que nous ne faisons PAS

- **Aucun score de crédibilité.** Aucune note, aucun classement. Chaque
  organisation est décrite par ses faits sourcés.
- **Aucune publication automatique d'un signal négatif.** Une sanction, une
  procédure judiciaire ou une action de régulateur n'est jamais publiée
  automatiquement : elle passe obligatoirement par la revue éditoriale.
- **Aucune information non sourcée.** Chaque événement porte une source
  (URL, éditeur, date d'accès). Un fait sans source n'entre pas.

## Ce que nous faisons

### 1. Collecte

Sources automatisées : registre IATI (d-portal) pour les financements
internationaux, liste consolidée des sanctions de l'ONU, recherche presse et
régulateurs (BCEAO, CIPRÉ, CSSBF). Source manuelle hebdomadaire : ARMP Bénin.

### 2. Dédoublonnage

Une activité IATI est une entité unique, identifiée par son identifiant
**global** (pas par pays). Quand la même activité est détectée dans plusieurs
pays, une seule fiche existe et les présences par pays sont enregistrées dans
`event_country_allocations`.

### 3. Rattachement aux organisations

- Identifiant IATI exact connu → rattachement automatique.
- Similarité de nom seule → **jamais** de fusion automatique : passage en
  revue humaine. Les fusions d'organisations ne se font que sur preuve.

### 4. Montants

- Un montant publié est affiché avec sa devise et sa source.
- Un montant absent ou nul est affiché « **Montant non publié** » et n'est
  jamais compté comme zéro.

### 5. Statuts d'un événement

| Statut | Signification | Public ? |
| --- | --- | --- |
| `pending_review` | En attente de revue | Non |
| `published` | Validé par la revue | Oui |
| `rejected` | Rejeté (source insuffisante) | Non |
| `disputed` | Contesté | Non |

### 6. Indice de traçabilité documentaire

Pour chaque organisation :

> indice = (activités avec un montant documentaire publié / activités uniques) × 100

C'est un indicateur de **documentabilité**, pas une note de fiabilité ni de
performance. Une organisation à indice faible est simplement peu documentée
dans nos sources publiques.

### 7. Historique

Toute décision éditoriale crée une version (`event_versions`) avec l'état
avant décision, l'auteur et le motif. L'historique n'est jamais purgé.

## Corrections et contestations

Toute personne peut contester un fait publié : la fiche passe en `disputed`
et fait l'objet d'une nouvelle revue avec traçabilité complète.

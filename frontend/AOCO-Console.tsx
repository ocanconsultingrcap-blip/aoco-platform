"use client";

// Console publique AOCO : faits sources uniquement, aucun score de credibilite.
// Regles affichees : "Montant non publié" quand amount_status != published ;
// encadre "Lecture prudente" ; indice de tracabilite documentaire, pas une note.
import { useEffect, useState } from "react";
import { fetchEvents, fetchOrganizations, fetchStats, AocoEvent, AocoOrganization } from "./api-client";

const PAYS: Record<string, string> = {
  BJ: "Bénin", TG: "Togo", SN: "Sénégal", CI: "Côte d'Ivoire", BF: "Burkina Faso",
};

export default function AocoConsole() {
  const [pays, setPays] = useState<string>("");
  const [events, setEvents] = useState<AocoEvent[]>([]);
  const [orgs, setOrgs] = useState<AocoOrganization[]>([]);
  const [stats, setStats] = useState<{ organizations: number; events: number; pending_review: number } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchEvents(pays ? { country: pays } : undefined)
      .then(setEvents)
      .catch((e) => setError(e.message));
  }, [pays]);

  useEffect(() => {
    fetchOrganizations().then(setOrgs).catch(() => {});
    fetchStats().then(setStats).catch(() => {});
  }, []);

  return (
    <main style={{ maxWidth: 1000, margin: "0 auto", padding: 24, fontFamily: "system-ui" }}>
      <h1>AOCO — Observatoire de la traçabilité organisationnelle</h1>
      <p style={{ color: "#555" }}>
        Des faits publics sourcés sur les organisations actives en Afrique de l'Ouest.
        Aucun score, aucune note : vous jugez sur les sources.
      </p>

      <div
        style={{
          background: "#fff8e1", border: "1px solid #e0c068", borderRadius: 8,
          padding: 16, margin: "16px 0",
        }}
      >
        <strong>Lecture prudente.</strong> Un montant absent est affiché « Montant non
        publié » : il n'est jamais compté comme zéro. L'indice de traçabilité mesure
        la part d'activités avec un montant documentaire publié ; ce n'est ni une note
        de fiabilité ni une évaluation de performance.
      </div>

      {stats && (
        <p style={{ color: "#666" }}>
          {stats.events} événements · {stats.organizations} organisations ·{" "}
          {stats.pending_review} en revue éditoriale
        </p>
      )}

      <div style={{ display: "flex", gap: 8, margin: "16px 0", flexWrap: "wrap" }}>
        <button onClick={() => setPays("")} style={pays === "" ? { fontWeight: 700 } : {}}>
          Tous les pays
        </button>
        {Object.entries(PAYS).map(([code, nom]) => (
          <button key={code} onClick={() => setPays(code)} style={pays === code ? { fontWeight: 700 } : {}}>
            {nom}
          </button>
        ))}
      </div>

      {error && <p style={{ color: "#b00" }}>{error}</p>}

      <h2>Événements publiés</h2>
      {events.map((e) => (
        <div key={e.id} style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16, margin: "10px 0" }}>
          <strong>{e.title}</strong>
          <div style={{ color: "#666", fontSize: 14 }}>
            {e.country_code && PAYS[e.country_code] ? PAYS[e.country_code] : e.country_code} ·{" "}
            {e.amount_status === "published"
              ? `${e.amount?.toLocaleString("fr-FR")} ${e.currency ?? "USD"}`
              : "Montant non publié"}{" "}
            · {e.source.publisher}
          </div>
          <a href={e.source.url} target="_blank" rel="noreferrer" style={{ fontSize: 14 }}>
            Preuve source
          </a>
        </div>
      ))}

      <h2>Organisations suivies</h2>
      <ul>
        {orgs.map((o) => (
          <li key={o.id}>
            <strong>{o.display_name}</strong> — indice de traçabilité :{" "}
            {o.metrics.traceability_index}/100 ({o.metrics.activities_with_published_amount}/
            {o.metrics.unique_activities} activités avec montant publié)
          </li>
        ))}
      </ul>
    </main>
  );
}

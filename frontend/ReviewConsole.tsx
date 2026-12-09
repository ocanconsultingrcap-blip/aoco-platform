"use client";

// Console de revue editoriale AOCO.
// Acces protege : jeton X-AOCO-Token (role viewer pour lire, editor pour decider).
import { useState } from "react";
import { fetchReviewQueue, decideReviewEvent } from "./api-client";

type QueueItem = {
  id: string;
  title: string;
  country_code: string | null;
  amount: number | null;
  amount_status: string;
  status: string;
  source_url: string | null;
};

const MOTIFS = [
  "Source primaire vérifiée (IATI)",
  "Montant corrigé après vérification",
  "Source insuffisante",
  "Doublon détecté",
];

export default function ReviewConsole() {
  const [token, setToken] = useState("");
  const [queue, setQueue] = useState<QueueItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [motif, setMotif] = useState(MOTIFS[0]);

  async function load(t: string) {
    try {
      setQueue(await fetchReviewQueue(t));
      setError(null);
    } catch (e: any) {
      setError(e.message);
    }
  }

  async function decide(id: string, decision: string) {
    try {
      await decideReviewEvent(token, id, decision, motif);
      await load(token);
    } catch (e: any) {
      setError(e.message);
    }
  }

  return (
    <main style={{ maxWidth: 900, margin: "0 auto", padding: 24, fontFamily: "system-ui" }}>
      <h1>AOCO — Console de revue éditoriale</h1>
      <p style={{ color: "#666" }}>
        Toute décision est historisée (event_versions) et exige un motif.
      </p>

      <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <input
          type="password"
          placeholder="Jeton éditorial"
          value={token}
          onChange={(e) => setToken(e.target.value)}
          style={{ flex: 1, padding: 8 }}
        />
        <button onClick={() => load(token)}>Charger la file</button>
      </div>

      <label>
        Motif :{" "}
        <select value={motif} onChange={(e) => setMotif(e.target.value)}>
          {MOTIFS.map((m) => <option key={m}>{m}</option>)}
        </select>
      </label>

      {error && <p style={{ color: "#b00" }}>{error}</p>}

      {queue.length === 0 && !error && <p>File vide : aucun événement en attente.</p>}

      {queue.map((item) => (
        <div key={item.id} style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16, margin: "12px 0" }}>
          <strong>{item.title}</strong>
          <div style={{ color: "#666", fontSize: 14 }}>
            {item.country_code} · {item.amount_status === "published"
              ? `${item.amount} USD`
              : "Montant non publié"} · statut : {item.status}
          </div>
          {item.source_url && (
            <a href={item.source_url} target="_blank" rel="noreferrer" style={{ fontSize: 14 }}>
              Voir la source
            </a>
          )}
          <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
            <button onClick={() => decide(item.id, "approve")} style={{ background: "#0a7", color: "#fff" }}>
              Approuver
            </button>
            <button onClick={() => decide(item.id, "reject")} style={{ background: "#c33", color: "#fff" }}>
              Rejeter
            </button>
            <button onClick={() => decide(item.id, "request_changes")}>
              Demander modification
            </button>
            <button onClick={() => decide(item.id, "mark_disputed")}>
              Marquer contesté
            </button>
          </div>
        </div>
      ))}
    </main>
  );
}

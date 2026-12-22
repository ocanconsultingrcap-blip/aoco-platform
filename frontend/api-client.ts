// Client API AOCO : appels vers le backend FastAPI.
const rawApi =
  (import.meta as any).env?.VITE_API_URL ||
  "https://aoco-platform-production.up.railway.app";
const cleanApi = rawApi.replace(/\/$/, "");
const API = cleanApi.endsWith("/api") ? cleanApi : `${cleanApi}/api`;

export interface AocoEvent {
  id: string;
  event_type: string;
  title: string;
  amount: number | null;
  currency: string | null;
  amount_status: "published" | "not_published";
  country_code: string | null;
  sector: string | null;
  status: string;
  verification_status: string;
  source: { publisher: string; url: string; accessed_at: string; reliability: string };
}

export interface OrgMetrics {
  unique_activities: number;
  activities_with_published_amount: number;
  traceability_index: number;
  active_risk_signals: number;
}

export interface AocoOrganization {
  id: string;
  slug: string;
  display_name: string;
  sector: string | null;
  metrics: OrgMetrics;
}

export async function fetchEvents(params?: { country?: string }): Promise<AocoEvent[]> {
  const query = params?.country ? `?country=${params.country}` : "";
  const response = await fetch(`${API}/events${query}`, { cache: "no-store" });
  if (!response.ok) throw new Error("API AOCO indisponible");
  return response.json();
}

export async function fetchOrganizations(): Promise<AocoOrganization[]> {
  const response = await fetch(`${API}/organizations`, { cache: "no-store" });
  if (!response.ok) throw new Error("API AOCO indisponible");
  return response.json();
}

export async function fetchStats(): Promise<{ organizations: number; events: number; pending_review: number }> {
  const response = await fetch(`${API}/stats`, { cache: "no-store" });
  if (!response.ok) throw new Error("API AOCO indisponible");
  return response.json();
}

// --- Revue editoriale (jeton requis) ---

function reviewHeaders(token: string) {
  return { "Content-Type": "application/json", "X-AOCO-Token": token };
}

export async function fetchReviewQueue(token: string) {
  const response = await fetch(`${API}/review/queue`, { headers: reviewHeaders(token), cache: "no-store" });
  if (response.status === 401) throw new Error("Jeton invalide ou droits insuffisants");
  return response.json();
}

export async function decideReviewEvent(
  token: string,
  eventId: string,
  decision: string,
  reason: string,
  amount?: number | null,
) {
  const response = await fetch(`${API}/review/events/${eventId}/decision`, {
    method: "POST",
    headers: reviewHeaders(token),
    body: JSON.stringify({ decision, reason, amount: amount ?? null }),
  });
  if (!response.ok) throw new Error("Décision refusée par l'API");
  return response.json();
}

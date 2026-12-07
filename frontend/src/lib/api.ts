import { setToken, getToken } from "./auth";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

function headers(): HeadersInit {
  const t = getToken();
  const h: Record<string, string> = { "Content-Type": "application/json" };
  if (t) h["Authorization"] = `Bearer ${t}`;
  return h;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { ...headers(), ...(init.headers || {}) },
  });
  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`API ${res.status} ${res.statusText}${body ? ": " + body : ""}`);
  }
  return (await res.json()) as T;
}

export const api = {
  health: () => request<{ status: string; service: string; version: string }>("/api/health"),
  login: async (email: string, password: string) => {
    const data = await request<{ access_token: string; token_type: string }>("/api/v1/auth/login", {
      method: "POST",
      body: new URLSearchParams({ username: email, password }).toString(),
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
    setToken(data.access_token);
    return data;
  },
  logout: () => setToken(null),
  register: (email: string, password: string, role = "reviewer") =>
    request<{ id: string; email: string; role: string }>("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, role }),
    }),
  dashboard: () => request<{ data: any }>("/api/v1/dashboard/overview"),
  listLeads: (params?: URLSearchParams) =>
    request<{ data: any[]; meta: any }>(`/api/v1/leads${params ? "?" + params.toString() : ""}`),
  getLead: (id: string) => request<{ data: any }>(`/api/v1/leads/${id}`),
  getLeadAssessment: (id: string) => request<{ data: any }>(`/api/v1/leads/${id}/assessment`),
  getLeadDraft: (id: string) => request<{ data: any }>(`/api/v1/leads/${id}/draft`),
  getLeadProfile: (id: string) => request<{ data: any }>(`/api/v1/leads/${id}/profile`),
  updateDraft: (id: string, body: any) =>
    request<{ data: any }>(`/api/v1/leads/${id}/draft`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),
  approveDraft: (id: string) =>
    request<{ data: any }>(`/api/v1/leads/${id}/approve`, { method: "POST" }),
  skipDraft: (id: string, body: any) =>
    request<{ data: any }>(`/api/v1/leads/${id}/skip`, { method: "POST", body: JSON.stringify(body) }),
  analyticsOverview: () => request<{ data: any }>("/api/v1/analytics/overview"),
  analyticsLeads: () => request<{ data: any[] }>("/api/v1/analytics/leads"),
  runIngestion: () => request<{ data: { inserted: number; skipped: number; total: number; demo_mode: boolean } }>("/api/v1/ingestion/run", { method: "POST" }),
};

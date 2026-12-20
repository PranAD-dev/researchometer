import { loadByok } from "../lib/byok";
import { getAccessToken } from "../lib/supabase";
import type { CitationJob, ExplanationResponse, Metrics, Provider } from "./types";

const BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

async function authHeaders(sendKey: boolean): Promise<Record<string, string>> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const token = await getAccessToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (sendKey) {
    const { apiKey } = loadByok();
    if (apiKey) headers["X-LLM-Key"] = apiKey;
  }
  return headers;
}

async function request<T>(path: string, init: RequestInit, sendKey = false): Promise<T> {
  const resp = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { ...(await authHeaders(sendKey)), ...(init.headers ?? {}) },
  });
  if (!resp.ok) {
    const detail = await resp.json().catch(() => ({ detail: resp.statusText }));
    throw new Error(detail.detail ?? `Request failed (${resp.status})`);
  }
  return resp.status === 204 ? (undefined as T) : ((await resp.json()) as T);
}

export interface ExplainBody {
  term: string;
  context: string;
  paper_id?: string;
  paper_title?: string;
  provider?: Provider;
  model?: string;
}

export function explain(body: ExplainBody): Promise<ExplanationResponse> {
  return request<ExplanationResponse>(
    "/explain",
    { method: "POST", body: JSON.stringify(body) },
    true,
  );
}

export function extractCitations(content: string): Promise<string[]> {
  return request<string[]>("/papers/extract-citations", {
    method: "POST",
    body: JSON.stringify({ content }),
  });
}

export function summarizeCitations(body: {
  paper_id: string;
  citations: string[];
  provider?: Provider;
  model?: string;
}): Promise<CitationJob> {
  return request<CitationJob>(
    "/citations/summarize",
    { method: "POST", body: JSON.stringify(body) },
    true,
  );
}

export function getJob(jobId: string): Promise<CitationJob> {
  return request<CitationJob>(`/citations/jobs/${jobId}`, { method: "GET" });
}

export function getMetrics(): Promise<Metrics> {
  return request<Metrics>("/metrics", { method: "GET" });
}

/** SSE stream of a citation job (dev/unauthenticated). Falls back to polling in the hook. */
export function streamJobUrl(jobId: string): string {
  return `${BASE}/citations/jobs/${jobId}/stream`;
}

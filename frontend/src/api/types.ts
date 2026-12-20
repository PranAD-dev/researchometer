export type Provider = "anthropic" | "openai" | "google";

export interface ExplanationResponse {
  term: string;
  explanation: string;
  provider: Provider;
  model: string;
  cached: boolean;
  latency_ms: number;
  tokens_in: number;
  tokens_out: number;
  est_cost_usd: number;
}

export type CitationStatus = "pending" | "fetching" | "summarizing" | "done" | "error";

export interface CitationSummary {
  summary: string;
  provider: Provider;
  model: string;
}

export interface Citation {
  id: string;
  raw: string;
  title?: string | null;
  external_id?: string | null;
  status: CitationStatus;
  error?: string | null;
  summary?: CitationSummary | null;
}

export interface CitationJob {
  job_id: string;
  paper_id: string;
  citations: Citation[];
}

export interface Metrics {
  total_requests: number;
  cache_hits: number;
  cache_misses: number;
  hit_rate: number;
  est_cost_usd: number;
  est_saved_usd: number;
  cost_reduction_pct: number;
  avg_cold_latency_ms: number;
  avg_cached_latency_ms: number;
}

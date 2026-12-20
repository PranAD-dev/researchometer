import type { Provider } from "../api/types";

/**
 * Bring-your-own-key settings, held only in the browser's localStorage. The key
 * is sent per-request via the X-LLM-Key header and never written to our server
 * unless the user explicitly opts to save it under /keys.
 */
export interface ByokConfig {
  provider: Provider;
  apiKey: string;
  model: string;
}

const STORAGE_KEY = "researchometer.byok";

export const DEFAULT_MODELS: Record<Provider, string> = {
  anthropic: "claude-opus-4-8",
  openai: "gpt-4o-mini",
  google: "gemini-1.5-flash",
};

export function loadByok(): ByokConfig {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) return JSON.parse(raw) as ByokConfig;
  } catch {
    /* ignore malformed storage */
  }
  return { provider: "anthropic", apiKey: "", model: DEFAULT_MODELS.anthropic };
}

export function saveByok(config: ByokConfig): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(config));
}

export function hasKey(): boolean {
  return loadByok().apiKey.trim().length > 0;
}

/** Enable the built-in simulated provider — no real API key required. */
export function enableDemo(): void {
  saveByok({ provider: "anthropic", apiKey: "demo", model: "demo-model" });
}

export function isDemo(): boolean {
  return loadByok().apiKey.trim().toLowerCase() === "demo";
}

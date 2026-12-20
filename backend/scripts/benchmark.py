"""Demonstrate the cache win: cold vs. cached explanation latency + cost.

Runs each term twice against a live API (first cold, then cached) and prints the
/metrics summary. Requires the API running and a provider key.

    API_BASE=http://localhost:8000 LLM_KEY=sk-... python scripts/benchmark.py
"""

from __future__ import annotations

import os
import time

import httpx

API_BASE = os.environ.get("API_BASE", "http://localhost:8000")
LLM_KEY = os.environ.get("LLM_KEY", "")

TERMS = [
    ("attention", "The attention mechanism lets the model weigh tokens by relevance."),
    ("softmax", "A softmax converts the logits into a probability distribution."),
    ("perplexity", "We report perplexity on the held-out validation set."),
]


def call(client: httpx.Client, term: str, context: str) -> dict:
    started = time.perf_counter()
    resp = client.post(
        f"{API_BASE}/explain",
        headers={"X-LLM-Key": LLM_KEY},
        json={"term": term, "context": context},
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()
    data["wall_ms"] = round((time.perf_counter() - started) * 1000, 1)
    return data


def main() -> None:
    if not LLM_KEY:
        raise SystemExit("Set LLM_KEY to a provider API key.")
    with httpx.Client() as client:
        for term, context in TERMS:
            cold = call(client, term, context)
            warm = call(client, term, context)
            print(
                f"{term:12s}  cold={cold['wall_ms']:>8.1f}ms  "
                f"cached={warm['wall_ms']:>7.1f}ms  (cached={warm['cached']})"
            )
        metrics = client.get(f"{API_BASE}/metrics", timeout=30).json()
    print("\n--- /metrics ---")
    print(f"hit rate:          {metrics['hit_rate'] * 100:.0f}%")
    print(f"cost reduction:    {metrics['cost_reduction_pct']:.0f}%")
    print(f"avg cold latency:  {metrics['avg_cold_latency_ms']:.0f} ms")
    print(f"avg cached latency:{metrics['avg_cached_latency_ms']:.1f} ms")


if __name__ == "__main__":
    main()

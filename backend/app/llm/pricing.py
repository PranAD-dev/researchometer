"""Per-model pricing used to estimate spend and cache savings.

Prices are USD per 1M tokens (input, output). They only need to be
approximately right — the metrics are a relative dashboard, not a bill.
"""

from __future__ import annotations

# (input $/MTok, output $/MTok)
PRICING: dict[str, tuple[float, float]] = {
    # Anthropic
    "claude-opus-4-8": (5.0, 25.0),
    "claude-sonnet-4-6": (3.0, 15.0),
    "claude-haiku-4-5": (1.0, 5.0),
    # OpenAI
    "gpt-4o": (2.5, 10.0),
    "gpt-4o-mini": (0.15, 0.60),
    # Google
    "gemini-1.5-pro": (1.25, 5.0),
    "gemini-1.5-flash": (0.075, 0.30),
}

# Fallback when a specific model id is not in the table.
PROVIDER_DEFAULT: dict[str, tuple[float, float]] = {
    "anthropic": (3.0, 15.0),
    "openai": (0.5, 1.5),
    "google": (0.5, 1.5),
}


def estimate_cost(provider: str, model: str, tokens_in: int, tokens_out: int) -> float:
    in_price, out_price = PRICING.get(model, PROVIDER_DEFAULT.get(provider, (1.0, 3.0)))
    return (tokens_in * in_price + tokens_out * out_price) / 1_000_000

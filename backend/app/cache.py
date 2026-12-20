"""Redis caching for generated explanations and citation summaries.

The cache is the mechanism behind two of the project's headline numbers:
repeat lookups are served from Redis in single-digit milliseconds instead of a
multi-second LLM round trip, and every hit avoids a paid generation. Hit/miss
counters and latency samples are kept in Redis so the metrics endpoint can
report the realised cost reduction.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

import redis.asyncio as redis

_HITS = "stats:hits"
_MISSES = "stats:misses"
_COLD_LATENCY = "stats:cold_latency_ms"  # list of samples (LPUSH, trimmed)
_WARM_LATENCY = "stats:warm_latency_ms"
_SPENT = "stats:spent_usd"  # actually paid (cache misses)
_SAVED = "stats:saved_usd"  # avoided by serving from cache (cache hits)
_LATENCY_CAP = 500  # keep the most recent N samples


def _hash(*parts: str) -> str:
    joined = "\x1f".join(parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:32]


def explanation_key(provider: str, model: str, term: str, context: str) -> str:
    """Stable key for a grounded explanation.

    Keyed on the surrounding context (not the whole paper) so the same term in
    the same passage hits, while the same term elsewhere misses and is re-grounded.
    """
    return "exp:" + _hash(provider, model, term.strip().lower(), context.strip())


def summary_key(provider: str, model: str, citation: str) -> str:
    return "sum:" + _hash(provider, model, citation.strip().lower())


class Cache:
    """Async JSON cache over Redis with built-in hit/miss + latency stats."""

    def __init__(self, client: redis.Redis, ttl_seconds: int) -> None:
        self._r = client
        self._ttl = ttl_seconds

    async def get(self, key: str) -> dict[str, Any] | None:
        raw = await self._r.get(key)
        return json.loads(raw) if raw else None

    async def set(self, key: str, value: dict[str, Any]) -> None:
        await self._r.set(key, json.dumps(value), ex=self._ttl)

    async def record_hit(self, latency_ms: float, saved_usd: float = 0.0) -> None:
        await self._r.incr(_HITS)
        await self._push_latency(_WARM_LATENCY, latency_ms)
        if saved_usd:
            await self._r.incrbyfloat(_SAVED, saved_usd)

    async def record_miss(self, latency_ms: float, spent_usd: float = 0.0) -> None:
        await self._r.incr(_MISSES)
        await self._push_latency(_COLD_LATENCY, latency_ms)
        if spent_usd:
            await self._r.incrbyfloat(_SPENT, spent_usd)

    async def _push_latency(self, key: str, latency_ms: float) -> None:
        await self._r.lpush(key, latency_ms)
        await self._r.ltrim(key, 0, _LATENCY_CAP - 1)

    async def stats(self) -> dict[str, float]:
        hits = int(await self._r.get(_HITS) or 0)
        misses = int(await self._r.get(_MISSES) or 0)
        cold = [float(x) for x in await self._r.lrange(_COLD_LATENCY, 0, -1)]
        warm = [float(x) for x in await self._r.lrange(_WARM_LATENCY, 0, -1)]
        spent = float(await self._r.get(_SPENT) or 0.0)
        saved = float(await self._r.get(_SAVED) or 0.0)
        total = hits + misses
        baseline = spent + saved  # what it would have cost with no cache
        return {
            "hits": hits,
            "misses": misses,
            "total": total,
            "hit_rate": (hits / total) if total else 0.0,
            "avg_cold_latency_ms": (sum(cold) / len(cold)) if cold else 0.0,
            "avg_warm_latency_ms": (sum(warm) / len(warm)) if warm else 0.0,
            "spent_usd": spent,
            "saved_usd": saved,
            "cost_reduction_pct": (saved / baseline * 100.0) if baseline else 0.0,
        }

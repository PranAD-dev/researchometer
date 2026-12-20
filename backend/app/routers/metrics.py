"""Cache / cost metrics dashboard endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.cache import Cache
from app.deps import get_cache
from app.models.schemas import MetricsResponse

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("", response_model=MetricsResponse)
async def metrics(cache: Cache = Depends(get_cache)) -> MetricsResponse:
    s = await cache.stats()
    return MetricsResponse(
        total_requests=int(s["total"]),
        cache_hits=int(s["hits"]),
        cache_misses=int(s["misses"]),
        hit_rate=round(s["hit_rate"], 4),
        est_cost_usd=round(s["spent_usd"], 6),
        est_saved_usd=round(s["saved_usd"], 6),
        cost_reduction_pct=round(s["cost_reduction_pct"], 2),
        avg_cold_latency_ms=round(s["avg_cold_latency_ms"], 2),
        avg_cached_latency_ms=round(s["avg_warm_latency_ms"], 2),
    )

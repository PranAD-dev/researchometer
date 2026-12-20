"""Liveness and readiness probes."""

from __future__ import annotations

from fastapi import APIRouter, Request

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready(request: Request) -> dict[str, str]:
    """Readiness probe that also pings Redis."""
    try:
        await request.app.state.redis.ping()
    except Exception as exc:  # noqa: BLE001 - surface the dependency failure
        return {"status": "degraded", "redis": repr(exc)}
    return {"status": "ok", "redis": "ok"}

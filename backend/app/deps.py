"""Shared FastAPI dependencies."""

from __future__ import annotations

from fastapi import Request

from app.cache import Cache


def get_cache(request: Request) -> Cache:
    settings = request.app.state.settings
    return Cache(request.app.state.redis, settings.cache_ttl_seconds)

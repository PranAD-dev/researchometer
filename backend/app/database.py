"""Thin, lazy Supabase client wrapper.

Supabase is optional in local development: when the credentials are absent the
helper returns ``None`` and the service layer falls back to cache-only / in-memory
behaviour so the explanation and citation flows still work end to end.
"""

from __future__ import annotations

from functools import lru_cache

from app.config import get_settings


@lru_cache
def get_supabase():
    """Return a configured Supabase client, or ``None`` if not configured."""
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_service_key:
        return None
    # Imported lazily so the dependency is not required for cache-only runs/tests.
    from supabase import create_client

    return create_client(settings.supabase_url, settings.supabase_service_key)


def is_configured() -> bool:
    return get_supabase() is not None

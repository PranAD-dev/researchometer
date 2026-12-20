"""Shared FastAPI dependencies."""

from __future__ import annotations

from fastapi import Header, HTTPException, Request

from app.cache import Cache
from app.database import get_supabase
from app.services.keys import KeyStore

# Stable id used for unauthenticated local development.
DEV_USER = "00000000-0000-0000-0000-000000000000"


def get_cache(request: Request) -> Cache:
    settings = request.app.state.settings
    return Cache(request.app.state.redis, settings.cache_ttl_seconds)


def get_keystore() -> KeyStore:
    return KeyStore(get_supabase())


async def get_current_user(
    request: Request, authorization: str | None = Header(default=None)
) -> str:
    """Resolve the user from a Supabase JWT, falling back to a dev user in debug."""
    settings = request.app.state.settings
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1]
        if settings.supabase_jwt_secret:
            from jose import JWTError, jwt

            try:
                claims = jwt.decode(
                    token,
                    settings.supabase_jwt_secret,
                    algorithms=["HS256"],
                    audience="authenticated",
                )
            except JWTError as exc:
                raise HTTPException(status_code=401, detail="Invalid token") from exc
            return claims.get("sub") or DEV_USER
    if settings.debug:
        return DEV_USER
    raise HTTPException(status_code=401, detail="Not authenticated")

"""Symmetric encryption for stored BYOK provider keys."""

from __future__ import annotations

from functools import lru_cache

from cryptography.fernet import Fernet

from app.config import get_settings


@lru_cache
def _fernet() -> Fernet | None:
    key = get_settings().encryption_key
    return Fernet(key.encode()) if key else None


def encrypt(plaintext: str) -> str:
    f = _fernet()
    if f is None:
        raise RuntimeError("ENCRYPTION_KEY is not configured; cannot persist keys")
    return f.encrypt(plaintext.encode()).decode()


def decrypt(token: str) -> str:
    f = _fernet()
    if f is None:
        raise RuntimeError("ENCRYPTION_KEY is not configured; cannot read keys")
    return f.decrypt(token.encode()).decode()


def generate_key() -> str:
    """Generate a fresh Fernet key (for the ENCRYPTION_KEY env var)."""
    return Fernet.generate_key().decode()

"""Storage and resolution of bring-your-own-key provider credentials.

When Supabase is configured keys are stored encrypted (Fernet) in
`user_api_keys`. Otherwise an in-memory map is used so local development works
without a database. Either way the plaintext key is only held transiently to
make a single LLM call — it is never returned to the client.
"""

from __future__ import annotations

from fastapi.concurrency import run_in_threadpool

from app import security
from app.models.schemas import ApiKeyInfo, Provider

# Process-local fallback store, keyed by (user_id, provider).
_memory: dict[tuple[str, str], dict] = {}


class KeyStore:
    def __init__(self, supabase) -> None:
        self._sb = supabase

    async def save(
        self, user_id: str, provider: Provider, api_key: str, label: str | None
    ) -> None:
        if self._sb is not None:
            row = {
                "user_id": user_id,
                "provider": provider.value,
                "encrypted_key": security.encrypt(api_key),
                "label": label,
            }
            await run_in_threadpool(
                lambda: self._sb.table("user_api_keys")
                .upsert(row, on_conflict="user_id,provider")
                .execute()
            )
        else:
            _memory[(user_id, provider.value)] = {"api_key": api_key, "label": label}

    async def get(self, user_id: str, provider: Provider) -> str | None:
        if self._sb is not None:
            res = await run_in_threadpool(
                lambda: self._sb.table("user_api_keys")
                .select("encrypted_key")
                .eq("user_id", user_id)
                .eq("provider", provider.value)
                .limit(1)
                .execute()
            )
            if res.data:
                return security.decrypt(res.data[0]["encrypted_key"])
            return None
        entry = _memory.get((user_id, provider.value))
        return entry["api_key"] if entry else None

    async def list(self, user_id: str) -> list[ApiKeyInfo]:
        if self._sb is not None:
            res = await run_in_threadpool(
                lambda: self._sb.table("user_api_keys")
                .select("provider,label,encrypted_key,created_at")
                .eq("user_id", user_id)
                .execute()
            )
            return [
                ApiKeyInfo(
                    provider=Provider(r["provider"]),
                    label=r.get("label"),
                    last4=security.decrypt(r["encrypted_key"])[-4:],
                    created_at=r.get("created_at"),
                )
                for r in res.data or []
            ]
        return [
            ApiKeyInfo(
                provider=Provider(prov),
                label=entry.get("label"),
                last4=entry["api_key"][-4:],
            )
            for (uid, prov), entry in _memory.items()
            if uid == user_id
        ]

    async def delete(self, user_id: str, provider: Provider) -> None:
        if self._sb is not None:
            await run_in_threadpool(
                lambda: self._sb.table("user_api_keys")
                .delete()
                .eq("user_id", user_id)
                .eq("provider", provider.value)
                .execute()
            )
        else:
            _memory.pop((user_id, provider.value), None)


async def resolve_key(
    store: KeyStore, user_id: str, provider: Provider, header_key: str | None
) -> str | None:
    """Prefer an ephemeral per-request key header, else the stored key."""
    if header_key:
        return header_key
    return await store.get(user_id, provider)

"""BYOK provider-key management."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.deps import get_current_user, get_keystore
from app.models.schemas import ApiKeyCreate, ApiKeyInfo, Provider
from app.services.keys import KeyStore

router = APIRouter(prefix="/keys", tags=["keys"])


@router.get("", response_model=list[ApiKeyInfo])
async def list_keys(
    user_id: str = Depends(get_current_user),
    store: KeyStore = Depends(get_keystore),
) -> list[ApiKeyInfo]:
    return await store.list(user_id)


@router.put("", response_model=ApiKeyInfo, status_code=201)
async def upsert_key(
    body: ApiKeyCreate,
    user_id: str = Depends(get_current_user),
    store: KeyStore = Depends(get_keystore),
) -> ApiKeyInfo:
    await store.save(user_id, body.provider, body.api_key, body.label)
    return ApiKeyInfo(provider=body.provider, label=body.label, last4=body.api_key[-4:])


@router.delete("/{provider}", status_code=204)
async def delete_key(
    provider: Provider,
    user_id: str = Depends(get_current_user),
    store: KeyStore = Depends(get_keystore),
) -> None:
    await store.delete(user_id, provider)

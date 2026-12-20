"""Highlight → grounded explanation endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header

from app.cache import Cache
from app.deps import get_cache, get_current_user, get_keystore
from app.models.schemas import ExplainRequest, ExplanationResponse
from app.services.explain import generate_explanation
from app.services.keys import KeyStore

router = APIRouter(tags=["explain"])


@router.post("/explain", response_model=ExplanationResponse)
async def explain(
    body: ExplainRequest,
    x_llm_key: str | None = Header(default=None, alias="X-LLM-Key"),
    user_id: str = Depends(get_current_user),
    cache: Cache = Depends(get_cache),
    store: KeyStore = Depends(get_keystore),
) -> ExplanationResponse:
    return await generate_explanation(
        cache=cache, store=store, user_id=user_id, req=body, header_key=x_llm_key
    )

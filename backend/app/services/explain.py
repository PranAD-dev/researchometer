"""Orchestrates a grounded explanation: cache → LLM → cache, with metrics.

This is the cache-first path that turns the resume's latency/cost numbers into
something observable: a hit returns the stored explanation after a single Redis
round trip (single-digit ms, $0), a miss pays one LLM call (seconds) and the
result is memoised for next time.
"""

from __future__ import annotations

from time import perf_counter

from fastapi import HTTPException

from app.cache import Cache, explanation_key
from app.config import get_settings
from app.llm import DEFAULT_MODELS, build_provider
from app.llm.pricing import estimate_cost
from app.llm.prompts import EXPLANATION_SYSTEM, build_explanation_prompt
from app.models.schemas import ExplainRequest, ExplanationResponse, Provider
from app.services.context import clamp_context
from app.services.keys import KeyStore, resolve_key


async def generate_explanation(
    *,
    cache: Cache,
    store: KeyStore,
    user_id: str,
    req: ExplainRequest,
    header_key: str | None,
) -> ExplanationResponse:
    settings = get_settings()
    provider = req.provider or Provider(settings.default_provider)
    model = req.model or DEFAULT_MODELS[provider.value]
    context = clamp_context(req.context)

    key = explanation_key(provider.value, model, req.term, context)

    # --- Cache hit: cheap and fast ---
    started = perf_counter()
    cached = await cache.get(key)
    if cached is not None:
        latency_ms = (perf_counter() - started) * 1000
        saved = estimate_cost(
            provider.value, cached["model"], cached["tokens_in"], cached["tokens_out"]
        )
        await cache.record_hit(latency_ms, saved)
        return ExplanationResponse(
            term=req.term,
            explanation=cached["explanation"],
            provider=provider,
            model=cached["model"],
            cached=True,
            latency_ms=int(latency_ms),
            tokens_in=cached["tokens_in"],
            tokens_out=cached["tokens_out"],
            est_cost_usd=0.0,
        )

    # --- Cache miss: resolve the user's key and call their chosen model ---
    api_key = await resolve_key(store, user_id, provider, header_key)
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail=f"No API key available for provider '{provider.value}'. "
            "Pass one via the X-LLM-Key header or save it under /keys.",
        )

    llm = build_provider(provider.value, api_key, model)
    try:
        result = await llm.complete(
            system=EXPLANATION_SYSTEM,
            prompt=build_explanation_prompt(req.term, context, req.paper_title),
            max_tokens=settings.explanation_max_tokens,
        )
    except Exception as exc:  # noqa: BLE001 - surface provider errors to the client
        raise HTTPException(status_code=502, detail=f"LLM provider error: {exc}") from exc

    latency_ms = (perf_counter() - started) * 1000
    cost = estimate_cost(provider.value, result.model, result.tokens_in, result.tokens_out)

    await cache.set(
        key,
        {
            "explanation": result.text,
            "model": result.model,
            "tokens_in": result.tokens_in,
            "tokens_out": result.tokens_out,
        },
    )
    await cache.record_miss(latency_ms, cost)

    return ExplanationResponse(
        term=req.term,
        explanation=result.text,
        provider=provider,
        model=result.model,
        cached=False,
        latency_ms=int(latency_ms),
        tokens_in=result.tokens_in,
        tokens_out=result.tokens_out,
        est_cost_usd=round(cost, 6),
    )

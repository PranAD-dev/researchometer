"""Celery task: fetch and summarize a single cited reference.

One task per citation runs independently, so the API can return immediately and
the frontend sees each summary land as its task finishes. Summaries are cached
in Redis (like explanations), so a reference cited across papers is summarized
once.
"""

from __future__ import annotations

import asyncio
from time import perf_counter

import redis.asyncio as redis

from app.cache import Cache, summary_key
from app.celery_app import celery
from app.config import get_settings
from app.llm import build_provider
from app.llm.pricing import estimate_cost
from app.llm.prompts import SUMMARY_SYSTEM, build_summary_prompt
from app.models.schemas import CitationStatus
from app.services.citations import update_citation
from app.services.sources import fetch_reference


@celery.task(name="summarize_citation")
def summarize_citation(
    job_id: str, index: int, raw: str, provider: str, model: str, api_key: str
) -> None:
    asyncio.run(_run(job_id, index, raw, provider, model, api_key))


async def _run(
    job_id: str, index: int, raw: str, provider: str, model: str, api_key: str
) -> None:
    settings = get_settings()
    client = redis.from_url(settings.redis_url, decode_responses=True)
    cache = Cache(client, settings.cache_ttl_seconds)
    try:
        await update_citation(client, job_id, index, status=CitationStatus.fetching.value)
        fetched = await fetch_reference(raw)

        await update_citation(client, job_id, index, status=CitationStatus.summarizing.value)

        key = summary_key(provider, model, raw)
        cached = await cache.get(key)
        if cached is not None:
            await cache.record_hit(
                5.0, estimate_cost(provider, model, cached["tokens_in"], cached["tokens_out"])
            )
            await update_citation(
                client, job_id, index, status=CitationStatus.done.value, summary=cached["summary"]
            )
            return

        llm = build_provider(provider, api_key, model)
        started = perf_counter()
        result = await llm.complete(
            system=SUMMARY_SYSTEM,
            prompt=build_summary_prompt(raw, fetched),
            max_tokens=settings.summary_max_tokens,
        )
        latency_ms = (perf_counter() - started) * 1000

        await cache.set(
            key,
            {
                "summary": result.text,
                "model": result.model,
                "tokens_in": result.tokens_in,
                "tokens_out": result.tokens_out,
            },
        )
        await cache.record_miss(
            latency_ms, estimate_cost(provider, result.model, result.tokens_in, result.tokens_out)
        )
        await update_citation(
            client, job_id, index, status=CitationStatus.done.value, summary=result.text
        )
    except Exception as exc:  # noqa: BLE001 - record the failure on the citation slot
        await update_citation(
            client, job_id, index, status=CitationStatus.error.value, error=str(exc)
        )
    finally:
        await client.aclose()

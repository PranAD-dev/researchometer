"""Citation summarization: enqueue background jobs and stream results."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.deps import get_current_user, get_keystore
from app.llm import DEFAULT_MODELS
from app.models.schemas import CitationJob, Provider, SummarizeCitationsRequest
from app.services.citations import create_job, get_job, is_terminal, to_job
from app.services.keys import KeyStore, resolve_key
from app.tasks.citations import summarize_citation

router = APIRouter(prefix="/citations", tags=["citations"])


@router.post("/summarize", response_model=CitationJob, status_code=202)
async def summarize(
    body: SummarizeCitationsRequest,
    request: Request,
    x_llm_key: str | None = Header(default=None, alias="X-LLM-Key"),
    user_id: str = Depends(get_current_user),
    store: KeyStore = Depends(get_keystore),
) -> CitationJob:
    if not body.citations:
        raise HTTPException(status_code=400, detail="No citations provided")
    provider = body.provider or Provider(request.app.state.settings.default_provider)
    model = body.model or DEFAULT_MODELS[provider.value]

    api_key = await resolve_key(store, user_id, provider, x_llm_key)
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail=f"No API key available for provider '{provider.value}'.",
        )

    redis = request.app.state.redis
    state = await create_job(redis, body.paper_id, body.citations, provider.value, model)

    # Fan out one background task per citation; the endpoint returns right away.
    for i, item in enumerate(state["citations"]):
        summarize_citation.delay(state["job_id"], i, item["raw"], provider.value, model, api_key)

    return to_job(state)


@router.get("/jobs/{job_id}", response_model=CitationJob)
async def job_status(job_id: str, request: Request) -> CitationJob:
    state = await get_job(request.app.state.redis, job_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return to_job(state)


@router.get("/jobs/{job_id}/stream")
async def job_stream(job_id: str, request: Request) -> StreamingResponse:
    """Server-sent events: push the job state until every citation is terminal."""
    redis = request.app.state.redis

    async def events():
        last = None
        for _ in range(300):  # ~5 min safety cap at 1s cadence
            state = await get_job(redis, job_id)
            if state is None:
                yield 'event: error\ndata: {"detail":"not found"}\n\n'
                return
            payload = to_job(state).model_dump_json()
            if payload != last:
                yield f"data: {payload}\n\n"
                last = payload
            if is_terminal(state):
                yield "event: done\ndata: {}\n\n"
                return
            await asyncio.sleep(1.0)

    return StreamingResponse(events(), media_type="text/event-stream")

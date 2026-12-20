"""Citation summarization job state, stored in Redis.

Each citation in a job gets its own Redis key so the Celery workers that process
them can update their own slot without racing on a shared JSON blob. The API
reads all slots to assemble a job view, which the frontend polls (or streams)
so summaries appear one-by-one as workers finish.
"""

from __future__ import annotations

import json
import uuid

from app.models.schemas import (
    Citation,
    CitationJob,
    CitationStatus,
    CitationSummary,
    Provider,
)
from app.services.sources import guess_title

JOB_TTL = 3600


def _meta_key(job_id: str) -> str:
    return f"job:{job_id}:meta"


def _cit_key(job_id: str, index: int) -> str:
    return f"job:{job_id}:cit:{index}"


async def create_job(
    redis, paper_id: str, citations: list[str], provider: str, model: str
) -> dict:
    job_id = uuid.uuid4().hex
    await redis.set(
        _meta_key(job_id),
        json.dumps({"job_id": job_id, "paper_id": paper_id, "count": len(citations)}),
        ex=JOB_TTL,
    )
    items = []
    for i, raw in enumerate(citations):
        item = {
            "id": uuid.uuid4().hex,
            "raw": raw,
            "title": guess_title(raw),
            "status": CitationStatus.pending.value,
            "summary": None,
            "error": None,
            "provider": provider,
            "model": model,
        }
        await redis.set(_cit_key(job_id, i), json.dumps(item), ex=JOB_TTL)
        items.append(item)
    return {"job_id": job_id, "paper_id": paper_id, "citations": items}


async def update_citation(redis, job_id: str, index: int, **changes) -> dict:
    raw = await redis.get(_cit_key(job_id, index))
    item = json.loads(raw) if raw else {}
    item.update(changes)
    await redis.set(_cit_key(job_id, index), json.dumps(item), ex=JOB_TTL)
    return item


async def get_job(redis, job_id: str) -> dict | None:
    meta_raw = await redis.get(_meta_key(job_id))
    if not meta_raw:
        return None
    meta = json.loads(meta_raw)
    items = []
    for i in range(meta["count"]):
        raw = await redis.get(_cit_key(job_id, i))
        if raw:
            items.append(json.loads(raw))
    return {"job_id": job_id, "paper_id": meta["paper_id"], "citations": items}


def to_citation(item: dict) -> Citation:
    summary = None
    if item.get("summary"):
        summary = CitationSummary(
            summary=item["summary"],
            provider=Provider(item["provider"]),
            model=item["model"],
        )
    return Citation(
        id=item["id"],
        raw=item["raw"],
        title=item.get("title"),
        external_id=item.get("external_id"),
        status=CitationStatus(item["status"]),
        error=item.get("error"),
        summary=summary,
    )


def to_job(state: dict) -> CitationJob:
    return CitationJob(
        job_id=state["job_id"],
        paper_id=state["paper_id"],
        citations=[to_citation(i) for i in state["citations"]],
    )


def is_terminal(state: dict) -> bool:
    return all(
        c["status"] in (CitationStatus.done.value, CitationStatus.error.value)
        for c in state["citations"]
    )

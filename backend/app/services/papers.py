"""Paper storage, arXiv ingest, and reference extraction."""

from __future__ import annotations

import re
import uuid

from fastapi.concurrency import run_in_threadpool

from app.models.schemas import Paper, PaperCreate, PaperSource
from app.services.sources import fetch_reference

# Process-local fallback store for dev without Supabase: paper_id -> record.
_papers: dict[str, dict] = {}

_REF_HEADER_RE = re.compile(r"\n\s*(references|bibliography)\s*\n", re.IGNORECASE)
_NUMBERED_RE = re.compile(r"\n(?=\s*(?:\[\d+\]|\d+\.)\s)")


class PaperStore:
    def __init__(self, supabase) -> None:
        self._sb = supabase

    async def create(self, user_id: str, data: PaperCreate) -> Paper:
        title = data.title or _derive_title(data.content) or "Untitled paper"
        if self._sb is not None:
            row = {
                "user_id": user_id,
                "title": title,
                "source": data.source.value,
                "external_id": data.external_id,
                "content": data.content,
            }
            res = await run_in_threadpool(
                lambda: self._sb.table("papers").insert(row).execute()
            )
            return _to_paper(res.data[0])
        pid = uuid.uuid4().hex
        rec = {
            "id": pid,
            "user_id": user_id,
            "title": title,
            "source": data.source.value,
            "external_id": data.external_id,
            "content": data.content,
        }
        _papers[pid] = rec
        return _to_paper(rec)

    async def get(self, user_id: str, paper_id: str) -> Paper | None:
        if self._sb is not None:
            res = await run_in_threadpool(
                lambda: self._sb.table("papers")
                .select("*")
                .eq("user_id", user_id)
                .eq("id", paper_id)
                .limit(1)
                .execute()
            )
            return _to_paper(res.data[0]) if res.data else None
        rec = _papers.get(paper_id)
        return _to_paper(rec) if rec and rec["user_id"] == user_id else None

    async def list(self, user_id: str) -> list[Paper]:
        if self._sb is not None:
            res = await run_in_threadpool(
                lambda: self._sb.table("papers")
                .select("*")
                .eq("user_id", user_id)
                .order("created_at", desc=True)
                .execute()
            )
            return [_to_paper(r) for r in res.data or []]
        return [_to_paper(r) for r in _papers.values() if r["user_id"] == user_id]


async def ingest_arxiv(store: PaperStore, user_id: str, arxiv_id: str) -> Paper:
    blob = await fetch_reference(f"arxiv:{arxiv_id}")
    title, _, abstract = (blob or "").partition("\n\n")
    data = PaperCreate(
        title=title.strip() or f"arXiv:{arxiv_id}",
        source=PaperSource.arxiv,
        external_id=arxiv_id,
        content=abstract.strip() or (blob or ""),
    )
    return await store.create(user_id, data)


def extract_references(content: str, limit: int = 60) -> list[str]:
    """Pull individual reference strings out of a paper's text."""
    m = _REF_HEADER_RE.search(content)
    tail = content[m.end():] if m else content
    chunks = _NUMBERED_RE.split(tail)
    if len(chunks) <= 1:
        chunks = re.split(r"\n\s*\n", tail)
    refs = []
    for c in chunks:
        cleaned = re.sub(r"\s+", " ", re.sub(r"^\s*(?:\[\d+\]|\d+\.)\s*", "", c)).strip()
        if len(cleaned) > 20:
            refs.append(cleaned)
    return refs[:limit]


def _derive_title(content: str) -> str | None:
    first = content.strip().splitlines()[0].strip() if content.strip() else ""
    return first[:200] or None


def _to_paper(rec: dict) -> Paper:
    return Paper(
        id=str(rec["id"]),
        title=rec["title"],
        source=PaperSource(rec.get("source", "text")),
        external_id=rec.get("external_id"),
        content=rec.get("content", ""),
        created_at=rec.get("created_at"),
    )

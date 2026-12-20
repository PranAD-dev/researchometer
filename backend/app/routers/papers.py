"""Paper ingest, retrieval, and reference extraction."""

from __future__ import annotations

from fastapi import APIRouter, Body, Depends, HTTPException

from app.database import get_supabase
from app.deps import get_current_user
from app.models.schemas import Paper, PaperCreate
from app.services.papers import PaperStore, extract_references, ingest_arxiv

router = APIRouter(prefix="/papers", tags=["papers"])


def get_store() -> PaperStore:
    return PaperStore(get_supabase())


@router.post("", response_model=Paper, status_code=201)
async def create_paper(
    body: PaperCreate,
    user_id: str = Depends(get_current_user),
    store: PaperStore = Depends(get_store),
) -> Paper:
    return await store.create(user_id, body)


@router.get("", response_model=list[Paper])
async def list_papers(
    user_id: str = Depends(get_current_user),
    store: PaperStore = Depends(get_store),
) -> list[Paper]:
    return await store.list(user_id)


@router.get("/{paper_id}", response_model=Paper)
async def get_paper(
    paper_id: str,
    user_id: str = Depends(get_current_user),
    store: PaperStore = Depends(get_store),
) -> Paper:
    paper = await store.get(user_id, paper_id)
    if paper is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper


@router.post("/ingest/arxiv", response_model=Paper, status_code=201)
async def ingest_from_arxiv(
    arxiv_id: str = Body(..., embed=True),
    user_id: str = Depends(get_current_user),
    store: PaperStore = Depends(get_store),
) -> Paper:
    return await ingest_arxiv(store, user_id, arxiv_id)


@router.post("/extract-citations", response_model=list[str])
async def extract_citations(content: str = Body(..., embed=True)) -> list[str]:
    """Stateless helper: split a paper's text into reference strings."""
    return extract_references(content)

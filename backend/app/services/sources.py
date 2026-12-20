"""Best-effort fetching of cited-reference metadata (arXiv, Crossref)."""

from __future__ import annotations

import re
from xml.etree import ElementTree as ET

import httpx

_ARXIV_RE = re.compile(r"arxiv[:\s]*([0-9]{4}\.[0-9]{4,5})", re.IGNORECASE)
_DOI_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:A-Z0-9]+)\b", re.IGNORECASE)
_QUOTED_RE = re.compile(r"[\"“]([^\"”]{6,200})[\"”]")

_ARXIV_API = "http://export.arxiv.org/api/query"
_CROSSREF_API = "https://api.crossref.org/works"


def guess_title(raw: str) -> str | None:
    """Heuristically pull a title out of a raw citation string."""
    m = _QUOTED_RE.search(raw)
    if m:
        return m.group(1).strip()
    # Fall back to the longest comma-delimited chunk that looks title-ish.
    parts = [p.strip() for p in raw.split(",") if len(p.strip()) > 15]
    return max(parts, key=len) if parts else None


async def fetch_reference(raw: str) -> str | None:
    """Return a short abstract/metadata blob for a citation, or None."""
    try:
        if m := _ARXIV_RE.search(raw):
            if text := await _fetch_arxiv(m.group(1)):
                return text
        if m := _DOI_RE.search(raw):
            if text := await _fetch_crossref_doi(m.group(1)):
                return text
        if title := guess_title(raw):
            return await _fetch_crossref_query(title)
    except Exception:  # noqa: BLE001 - fetching is best effort; summarise from the raw string
        return None
    return None


async def _fetch_arxiv(arxiv_id: str) -> str | None:
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(_ARXIV_API, params={"id_list": arxiv_id, "max_results": 1})
        resp.raise_for_status()
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = ET.fromstring(resp.text).find("a:entry", ns)
    if entry is None:
        return None
    title = (entry.findtext("a:title", default="", namespaces=ns) or "").strip()
    summary = (entry.findtext("a:summary", default="", namespaces=ns) or "").strip()
    return f"{title}\n\n{summary}".strip() or None


async def _fetch_crossref_doi(doi: str) -> str | None:
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(f"{_CROSSREF_API}/{doi}")
        resp.raise_for_status()
        item = resp.json().get("message", {})
    return _crossref_blob(item)


async def _fetch_crossref_query(title: str) -> str | None:
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(
            _CROSSREF_API, params={"query.bibliographic": title, "rows": 1}
        )
        resp.raise_for_status()
        items = resp.json().get("message", {}).get("items", [])
    return _crossref_blob(items[0]) if items else None


def _crossref_blob(item: dict) -> str | None:
    title = " ".join(item.get("title", []) or [])
    abstract = re.sub(r"<[^>]+>", "", item.get("abstract", "") or "")
    authors = ", ".join(
        f"{a.get('given', '')} {a.get('family', '')}".strip()
        for a in item.get("author", [])[:3]
    )
    blob = "\n".join(p for p in (title, authors, abstract) if p).strip()
    return blob or None

"""Helpers for building the grounding context around a highlighted term."""

from __future__ import annotations


def clamp_context(context: str, max_chars: int = 2000) -> str:
    """Trim context to a bounded window, centred on the text where possible."""
    context = context.strip()
    if len(context) <= max_chars:
        return context
    half = max_chars // 2
    return context[:half] + " … " + context[-half:]


def window_around(text: str, term: str, radius: int = 600) -> str:
    """Extract a window of `text` surrounding the first occurrence of `term`.

    Used when the client sends only a paper id + term and the server already
    holds the paper's text — the surrounding passage becomes the grounding.
    """
    if not text:
        return ""
    idx = text.lower().find(term.strip().lower())
    if idx == -1:
        return text[: radius * 2].strip()
    start = max(0, idx - radius)
    end = min(len(text), idx + len(term) + radius)
    snippet = text[start:end].strip()
    return ("… " if start else "") + snippet + (" …" if end < len(text) else "")

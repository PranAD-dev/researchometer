"""Prompt templates for grounded explanations and citation summaries."""

from __future__ import annotations

EXPLANATION_SYSTEM = (
    "You are a precise research assistant embedded in a paper reader. A user has "
    "highlighted a term while reading a paper. Explain the highlighted term so a "
    "capable non-specialist understands it.\n"
    "Rules:\n"
    "- Ground the explanation in the SURROUNDING CONTEXT from the paper. Explain how "
    "the term is used *here*, not just its textbook definition.\n"
    "- Expand acronyms and define notation when possible.\n"
    "- Be concise: 2-4 sentences. No preamble, no 'Here is', just the explanation.\n"
    "- If the context is insufficient, give the general meaning and say the passage "
    "does not elaborate. Never invent paper-specific claims."
)

SUMMARY_SYSTEM = (
    "You summarize a cited reference for a researcher skimming a paper's bibliography. "
    "Given a citation and any fetched abstract/metadata, write a 2-3 sentence summary of "
    "what the cited work is about and why a reader of the citing paper would care. "
    "Be factual and concise; if little information is available, say so plainly."
)


def build_explanation_prompt(term: str, context: str, paper_title: str | None) -> str:
    title_line = f"PAPER TITLE: {paper_title}\n\n" if paper_title else ""
    context_block = context.strip() or "(no surrounding context was provided)"
    return (
        f"{title_line}"
        f"SURROUNDING CONTEXT:\n\"\"\"\n{context_block}\n\"\"\"\n\n"
        f"HIGHLIGHTED TERM: {term.strip()}\n\n"
        "Explain the highlighted term as used in this context."
    )


def build_summary_prompt(citation: str, fetched: str | None) -> str:
    fetched_block = ""
    if fetched:
        fetched_block = f'\n\nFETCHED ABSTRACT/METADATA:\n"""\n{fetched.strip()}\n"""'
    return f"CITATION:\n{citation.strip()}{fetched_block}\n\nSummarize this reference."

"""A simulated provider so the app is demoable with no real API key.

Selected when the resolved key is the literal string ``demo``. It fabricates a
plausible, context-aware response and sleeps briefly to emulate a real LLM round
trip — which makes the cold-vs-cached latency difference visible in the UI.
"""

from __future__ import annotations

import asyncio
import re

from app.llm.base import LLMProvider, LLMResult

_TERM_RE = re.compile(r"HIGHLIGHTED TERM:\s*(.+)")
_CITATION_RE = re.compile(r"CITATION:\s*\n(.+)")


class DemoProvider(LLMProvider):
    name = "demo"
    default_model = "demo-model"

    async def complete(self, *, system: str, prompt: str, max_tokens: int) -> LLMResult:
        await asyncio.sleep(1.1)  # emulate a real generation latency
        text = self._summary(prompt) if "CITATION:" in prompt else self._explanation(prompt)
        return LLMResult(
            text=text,
            model=self.model,
            provider=self.name,
            tokens_in=min(len(prompt) // 4, 1500),
            tokens_out=max(len(text) // 4, 1),
        )

    def _explanation(self, prompt: str) -> str:
        m = _TERM_RE.search(prompt)
        term = (m.group(1).strip() if m else "this term").strip()
        return (
            f"“{term}” (demo explanation). In the surrounding passage, {term} refers "
            f"to a concept the authors use to develop their argument. This is simulated text from "
            f"ResearchoMeter's built-in demo provider — plug in your own Anthropic, OpenAI, or "
            f"Google key under “Set API key” to get real, grounded explanations."
        )

    def _summary(self, prompt: str) -> str:
        m = _CITATION_RE.search(prompt)
        ref = (m.group(1).strip() if m else "this reference")[:80]
        return (
            f"(Demo summary) This reference — {ref} — is summarized here by the built-in demo "
            f"provider. With a real BYOK key, the background worker fetches the cited paper's "
            f"metadata and generates an actual summary."
        )

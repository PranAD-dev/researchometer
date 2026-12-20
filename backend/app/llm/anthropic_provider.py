"""Anthropic provider, built on the official `anthropic` SDK."""

from __future__ import annotations

from anthropic import AsyncAnthropic

from app.llm.base import LLMProvider, LLMResult


class AnthropicProvider(LLMProvider):
    name = "anthropic"
    default_model = "claude-opus-4-8"

    async def complete(self, *, system: str, prompt: str, max_tokens: int) -> LLMResult:
        client = AsyncAnthropic(api_key=self.api_key)
        resp = await client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(
            block.text for block in resp.content if getattr(block, "type", None) == "text"
        )
        return LLMResult(
            text=text.strip(),
            model=resp.model,
            provider=self.name,
            tokens_in=resp.usage.input_tokens,
            tokens_out=resp.usage.output_tokens,
        )

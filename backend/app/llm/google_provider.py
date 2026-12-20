"""Google Gemini provider over the Generative Language HTTP API."""

from __future__ import annotations

import httpx

from app.llm.base import LLMProvider, LLMResult

_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


class GoogleProvider(LLMProvider):
    name = "google"
    default_model = "gemini-1.5-flash"

    async def complete(self, *, system: str, prompt: str, max_tokens: int) -> LLMResult:
        payload = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": max_tokens},
        }
        url = f"{_BASE}/{self.model}:generateContent"
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, params={"key": self.api_key}, json=payload)
            resp.raise_for_status()
            data = resp.json()
        candidate = data["candidates"][0]
        text = "".join(part.get("text", "") for part in candidate["content"]["parts"])
        usage = data.get("usageMetadata", {})
        return LLMResult(
            text=text.strip(),
            model=self.model,
            provider=self.name,
            tokens_in=usage.get("promptTokenCount", 0),
            tokens_out=usage.get("candidatesTokenCount", 0),
        )

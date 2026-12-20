"""Factory that turns a provider name + BYOK key into an LLMProvider."""

from __future__ import annotations

from app.llm.anthropic_provider import AnthropicProvider
from app.llm.base import LLMProvider
from app.llm.google_provider import GoogleProvider
from app.llm.openai_provider import OpenAIProvider

_PROVIDERS: dict[str, type[LLMProvider]] = {
    "anthropic": AnthropicProvider,
    "openai": OpenAIProvider,
    "google": GoogleProvider,
}

DEFAULT_MODELS: dict[str, str] = {
    name: cls.default_model for name, cls in _PROVIDERS.items()
}


def build_provider(provider: str, api_key: str, model: str | None = None) -> LLMProvider:
    try:
        cls = _PROVIDERS[provider]
    except KeyError as exc:
        raise ValueError(f"Unknown provider: {provider!r}") from exc
    return cls(api_key=api_key, model=model)

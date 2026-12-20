"""Base types for LLM providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(slots=True)
class LLMResult:
    text: str
    model: str
    provider: str
    tokens_in: int = 0
    tokens_out: int = 0


class LLMProvider(ABC):
    """A single provider behind the BYOK system.

    Implementations are constructed per-request from the caller's own API key,
    so no provider credentials are ever stored in the process environment.
    """

    name: str = "base"
    default_model: str = ""

    def __init__(self, api_key: str, model: str | None = None) -> None:
        if not api_key:
            raise ValueError(f"{self.name}: an API key is required")
        self.api_key = api_key
        self.model = model or self.default_model

    @abstractmethod
    async def complete(self, *, system: str, prompt: str, max_tokens: int) -> LLMResult:
        """Return a single completion for a system + user prompt."""
        raise NotImplementedError

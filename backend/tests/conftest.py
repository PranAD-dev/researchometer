"""Shared test fixtures: fake Redis, a wired TestClient, and a stub LLM."""

from __future__ import annotations

import fakeredis.aioredis
import pytest
from fastapi.testclient import TestClient

from app.cache import Cache
from app.llm.base import LLMResult


class FakeProvider:
    """Deterministic stand-in for a real LLM provider."""

    def __init__(self, api_key: str, model: str | None = None) -> None:
        self.api_key = api_key
        self.model = model or "fake-model"
        self.calls = 0

    async def complete(self, *, system: str, prompt: str, max_tokens: int) -> LLMResult:
        self.calls += 1
        return LLMResult(
            text=f"Explanation for: {prompt[:30]}",
            model=self.model,
            provider="anthropic",
            tokens_in=120,
            tokens_out=60,
        )


@pytest.fixture
def fake_redis():
    return fakeredis.aioredis.FakeRedis(decode_responses=True)


@pytest.fixture(autouse=True)
def _clear_memory_stores():
    """Reset process-local dev stores between tests."""
    from app.services import keys, papers

    keys._memory.clear()
    papers._papers.clear()
    yield
    keys._memory.clear()
    papers._papers.clear()


@pytest.fixture
def stub_llm(monkeypatch):
    """Replace build_provider everywhere it is used with FakeProvider."""

    def _build(provider: str, api_key: str, model: str | None = None):
        return FakeProvider(api_key, model)

    monkeypatch.setattr("app.services.explain.build_provider", _build)
    monkeypatch.setattr("app.tasks.citations.build_provider", _build)
    return _build


@pytest.fixture
def client(fake_redis):
    from app.deps import get_cache
    from app.main import app

    app.dependency_overrides[get_cache] = lambda: Cache(fake_redis, 3600)
    with TestClient(app) as c:
        app.state.redis = fake_redis  # replace the real client from lifespan
        yield c
    app.dependency_overrides.clear()

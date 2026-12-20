from app.cache import Cache
from app.models.schemas import ExplainRequest
from app.services.explain import generate_explanation
from app.services.keys import KeyStore


async def test_miss_then_hit(fake_redis, stub_llm):
    cache = Cache(fake_redis, 3600)
    store = KeyStore(None)
    req = ExplainRequest(term="softmax", context="the softmax normalizes logits")

    first = await generate_explanation(
        cache=cache, store=store, user_id="u1", req=req, header_key="sk-test"
    )
    assert first.cached is False
    assert first.explanation.startswith("Explanation for:")
    assert first.est_cost_usd > 0
    assert first.model == "claude-opus-4-8"

    second = await generate_explanation(
        cache=cache, store=store, user_id="u1", req=req, header_key="sk-test"
    )
    assert second.cached is True
    assert second.est_cost_usd == 0.0
    assert second.explanation == first.explanation

    stats = await cache.stats()
    assert stats["hits"] == 1
    assert stats["misses"] == 1
    assert stats["saved_usd"] > 0


async def test_no_key_raises(fake_redis, stub_llm):
    import pytest
    from fastapi import HTTPException

    cache = Cache(fake_redis, 3600)
    store = KeyStore(None)
    req = ExplainRequest(term="softmax", context="ctx")
    with pytest.raises(HTTPException) as exc:
        await generate_explanation(
            cache=cache, store=store, user_id="u1", req=req, header_key=None
        )
    assert exc.value.status_code == 400

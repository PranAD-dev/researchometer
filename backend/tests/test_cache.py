from app.cache import Cache, explanation_key, summary_key


def test_explanation_key_is_stable_and_context_sensitive():
    k1 = explanation_key("anthropic", "claude-opus-4-8", "attention", "context A")
    k2 = explanation_key("anthropic", "claude-opus-4-8", "attention", "context A")
    k3 = explanation_key("anthropic", "claude-opus-4-8", "attention", "context B")
    assert k1 == k2
    assert k1 != k3
    assert k1.startswith("exp:")


def test_summary_key_prefix():
    assert summary_key("openai", "gpt-4o-mini", "Smith et al. 2020").startswith("sum:")


async def test_cache_roundtrip(fake_redis):
    cache = Cache(fake_redis, ttl_seconds=60)
    assert await cache.get("missing") is None
    await cache.set("k", {"explanation": "hi", "model": "m", "tokens_in": 1, "tokens_out": 2})
    assert (await cache.get("k"))["explanation"] == "hi"


async def test_stats_track_hits_misses_and_cost_reduction(fake_redis):
    cache = Cache(fake_redis, ttl_seconds=60)
    await cache.record_miss(5000.0, spent_usd=0.01)
    await cache.record_miss(5000.0, spent_usd=0.01)
    await cache.record_hit(8.0, saved_usd=0.01)

    s = await cache.stats()
    assert s["hits"] == 1
    assert s["misses"] == 2
    assert s["total"] == 3
    assert round(s["hit_rate"], 3) == round(1 / 3, 3)
    # Paid $0.02, saved $0.01 → baseline $0.03 → ~33% reduction.
    assert 30 < s["cost_reduction_pct"] < 40
    assert s["avg_cold_latency_ms"] == 5000.0
    assert s["avg_warm_latency_ms"] == 8.0

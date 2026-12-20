def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_ready_pings_redis(client):
    body = client.get("/ready").json()
    assert body["status"] == "ok"
    assert body["redis"] == "ok"


def test_metrics_starts_empty(client):
    body = client.get("/metrics").json()
    assert body["total_requests"] == 0
    assert body["cost_reduction_pct"] == 0.0


def test_explain_endpoint_miss_then_hit(client, stub_llm):
    payload = {"term": "softmax", "context": "the softmax normalizes a vector of logits"}
    headers = {"X-LLM-Key": "sk-test"}

    r1 = client.post("/explain", json=payload, headers=headers)
    assert r1.status_code == 200
    assert r1.json()["cached"] is False

    r2 = client.post("/explain", json=payload, headers=headers)
    assert r2.json()["cached"] is True

    metrics = client.get("/metrics").json()
    assert metrics["cache_hits"] == 1
    assert metrics["cache_misses"] == 1
    assert metrics["est_saved_usd"] > 0


def test_explain_requires_key(client, stub_llm):
    r = client.post("/explain", json={"term": "x", "context": "y"})
    assert r.status_code == 400


def test_keys_crud(client):
    assert client.get("/keys").json() == []
    r = client.put("/keys", json={"provider": "openai", "api_key": "sk-abcd1234", "label": "work"})
    assert r.status_code == 201
    assert r.json()["last4"] == "1234"

    listed = client.get("/keys").json()
    assert len(listed) == 1 and listed[0]["provider"] == "openai"

    assert client.delete("/keys/openai").status_code == 204
    assert client.get("/keys").json() == []


def test_papers_create_get_list(client):
    r = client.post("/papers", json={"title": "My Paper", "content": "Line one\nLine two"})
    assert r.status_code == 201
    pid = r.json()["id"]

    assert client.get(f"/papers/{pid}").json()["title"] == "My Paper"
    assert len(client.get("/papers").json()) == 1
    assert client.get("/papers/does-not-exist").status_code == 404


def test_extract_citations_endpoint(client):
    content = 'Body.\n\nReferences\n[1] A. Smith, "Deep nets", 2019.\n[2] B. Jones, "Nets", 2020.\n'
    refs = client.post("/papers/extract-citations", json={"content": content}).json()
    assert len(refs) == 2


def test_summarize_enqueues_job(client, stub_llm, monkeypatch):
    # Don't require a running Celery worker: capture the fan-out instead.
    import app.routers.citations as cit

    enqueued = []
    monkeypatch.setattr(
        cit.summarize_citation, "delay", lambda *args: enqueued.append(args)
    )

    r = client.post(
        "/citations/summarize",
        json={"paper_id": "p1", "citations": ["Smith 2019", "Jones 2017"]},
        headers={"X-LLM-Key": "sk-test"},
    )
    assert r.status_code == 202
    body = r.json()
    assert len(body["citations"]) == 2
    assert all(c["status"] == "pending" for c in body["citations"])
    assert len(enqueued) == 2

from app.services.citations import (
    create_job,
    get_job,
    is_terminal,
    to_job,
    update_citation,
)


async def test_job_lifecycle(fake_redis):
    state = await create_job(
        fake_redis, "paper-1", ["Smith 2019", "Jones 2017"], "anthropic", "claude-opus-4-8"
    )
    job_id = state["job_id"]
    assert len(state["citations"]) == 2
    assert not is_terminal(state)

    job = to_job(await get_job(fake_redis, job_id))
    assert job.citations[0].status.value == "pending"

    await update_citation(fake_redis, job_id, 0, status="done", summary="A summary")
    await update_citation(fake_redis, job_id, 1, status="error", error="boom")

    refreshed = await get_job(fake_redis, job_id)
    assert is_terminal(refreshed)
    mapped = to_job(refreshed)
    assert mapped.citations[0].summary.summary == "A summary"
    assert mapped.citations[1].error == "boom"


async def test_citation_task_run_caches_summary(fake_redis, monkeypatch, stub_llm):
    import app.tasks.citations as task_mod

    async def fake_fetch(_raw):
        return "Fetched abstract."

    monkeypatch.setattr(task_mod, "fetch_reference", fake_fetch)
    monkeypatch.setattr(task_mod.redis, "from_url", lambda *a, **k: fake_redis)

    state = await create_job(
        fake_redis, "paper-1", ["Attention is all you need, 2017"], "anthropic", "claude-opus-4-8"
    )
    await task_mod._run(state["job_id"], 0, state["citations"][0]["raw"], "anthropic",
                        "claude-opus-4-8", "sk-test")

    job = to_job(await get_job(fake_redis, state["job_id"]))
    assert job.citations[0].status.value == "done"
    assert job.citations[0].summary.summary.startswith("Explanation for:")

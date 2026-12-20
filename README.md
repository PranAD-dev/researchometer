# ResearchoMeter

An open-source research-paper reader. Highlight any term and get a
context-aware explanation **grounded in the paper you're reading**, powered by
the LLM of your choice through a bring-your-own-key (BYOK) system.

- **Grounded explanations.** Select a term; an explanation appears in a popover,
  written against the surrounding text of *this* paper — not the open web.
- **Bring your own key.** Use Anthropic, OpenAI, or Google. Your key lives in
  your browser and is sent per request, or can be saved encrypted server-side.
- **Fast and cheap on repeats.** Explanations and citation summaries are cached
  in Redis, so repeat lookups return in ~10 ms instead of a multi-second LLM
  call, and repeated generations aren't paid for twice.
- **Citations summarized in the background.** A Celery + Redis job queue fetches
  and summarizes cited papers while the UI stays responsive; summaries stream in
  as they complete.

| Layer    | Tech                                              |
| -------- | ------------------------------------------------- |
| Backend  | FastAPI (Python 3.11+)                             |
| Frontend | React + Vite + TypeScript                         |
| Database | Supabase (Postgres + Auth, row-level security)    |
| Cache    | Redis                                             |
| Jobs     | Celery (Redis broker + backend)                   |
| LLM      | BYOK — Anthropic (official SDK) / OpenAI / Google |

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full design.

## Quickstart (Docker)

```bash
docker compose up --build
# API  → http://localhost:8000  (docs at /docs)
# Web  → http://localhost:5173
```

This runs Redis, the API, a Celery worker, and the web app. It works
cache-only out of the box (no Supabase required); add credentials to enable
persistence and auth.

## Quickstart (manual)

Requires Redis running locally (`brew install redis && redis-server`).

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000      # API
celery -A app.celery_app.celery worker -l info # worker (separate shell)

# Frontend
cd frontend
npm install
npm run dev                                     # http://localhost:5173
```

`make help` lists shortcuts for all of the above.

## Using it

1. Open the web app and click **Set API key** — choose a provider and paste your
   key (stored only in your browser).
2. Paste a paper's text and click **Start reading**.
3. **Select any term** → a grounded explanation pops up. Select it again to see
   the cached, ~10 ms response (watch the top-bar metrics move).
4. Click **Find & summarize citations** to fan out background summaries of the
   paper's references; they stream into the sidebar as each finishes.

## Configuration

Copy the example env files and fill in what you need:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Supabase and the key-encryption secret are optional for local use. To enable
encrypted server-side key storage, generate a Fernet key:

```bash
python -c "from app.security import generate_key; print(generate_key())"  # → ENCRYPTION_KEY
```

To enable persistence + auth, create a Supabase project, run
[`supabase/schema.sql`](supabase/schema.sql), and set `SUPABASE_*` in
`backend/.env` and `VITE_SUPABASE_*` in `frontend/.env`.

## API

| Method | Path                           | Description                                  |
| ------ | ------------------------------ | -------------------------------------------- |
| POST   | `/explain`                     | Grounded explanation for a highlighted term  |
| POST   | `/papers`                      | Store a paper                                |
| POST   | `/papers/ingest/arxiv`         | Fetch + store a paper from arXiv             |
| POST   | `/papers/extract-citations`    | Split a paper's text into reference strings  |
| POST   | `/citations/summarize`         | Enqueue background summaries (returns `202`) |
| GET    | `/citations/jobs/{id}`         | Poll a summarization job                     |
| GET    | `/citations/jobs/{id}/stream`  | Server-sent events for a job                 |
| GET/PUT/DELETE | `/keys`                | Manage saved BYOK keys                        |
| GET    | `/metrics`                     | Cache hit rate, cost reduction, latencies    |

Interactive docs at `http://localhost:8000/docs`.

## Tests

```bash
cd backend && pytest -q        # 27 tests — cache, LLM layer, explain, citations, API
ruff check app tests           # lint
cd frontend && npm run build   # typecheck + build
```

The backend tests run with no live services (Redis is faked, providers stubbed).

To see the cache win against a live API (cold vs. cached latency + the cost
reduction `/metrics` reports):

```bash
API_BASE=http://localhost:8000 LLM_KEY=sk-... python backend/scripts/benchmark.py
```

## Project layout

```
backend/   FastAPI app, LLM providers, cache, Celery tasks, tests
frontend/  Vite + React + TS reader UI
supabase/  Postgres schema with row-level security
docs/      Architecture notes
```

## License

MIT — see [LICENSE](LICENSE).

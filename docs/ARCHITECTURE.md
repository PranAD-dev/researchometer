# Architecture

ResearchoMeter is a small monorepo: a FastAPI backend, a React frontend, Redis
for caching and as the Celery broker, Celery for background work, and Supabase
(Postgres + Auth) for persistence.

```
                ┌────────────┐   highlight term    ┌──────────────────────┐
   React (Vite) │  Reader UI │ ──────────────────▶ │ FastAPI /explain     │
   BYOK in      │  Popover   │ ◀────────────────── │  cache → LLM → cache │
   localStorage │  Sidebar   │   explanation        └─────────┬────────────┘
                └─────┬──────┘                                │
                      │ summarize citations                   │ hit/miss, cost, latency
                      ▼                                        ▼
            ┌──────────────────┐   enqueue    ┌──────────┐   ┌───────────────┐
            │ FastAPI          │ ───────────▶ │  Redis   │◀──│  Celery worker │
            │ /citations/...   │   SSE/poll   │ cache +  │   │  fetch + sum.  │
            └──────────────────┘ ◀─────────── │  broker  │   └───────┬───────┘
                      │                        └──────────┘           │ arXiv / Crossref
                      ▼                                               ▼
               ┌────────────┐                                  cited-paper metadata
               │  Supabase  │  papers, explanations, citations, keys, usage
               └────────────┘
```

## Request flow: a grounded explanation

1. The user selects a term in the reader. The frontend captures the term plus a
   ±450-character **window of surrounding text** and `POST`s it to `/explain`
   with the user's key in the `X-LLM-Key` header.
2. `services/explain.generate_explanation` builds a cache key from
   `(provider, model, term, surrounding-context)` — see `cache.explanation_key`.
   Keying on the surrounding context (not the whole paper) means the same term
   in the same passage is a hit, while the same term elsewhere is re-grounded.
3. **Hit** → the stored explanation is returned after a single Redis round trip
   (single-digit ms, `$0`), and the avoided generation cost is booked as savings.
4. **Miss** → the chosen provider is called with a prompt that instructs the
   model to explain the term *as used in this passage*. The result is memoised
   and the realised cost is booked as spend.

The prompt (`llm/prompts.py`) is what makes explanations *grounded*: the
surrounding passage is passed as context and the model is told to explain how
the term is used there, not just give a textbook definition.

## Caching, cost, and latency

The cache is the mechanism behind the headline numbers:

- **Latency.** A cold request is a multi-second LLM call; a warm request is a
  Redis `GET` + JSON decode (~10 ms). Every response carries `cached` and
  `latency_ms`, and the metrics endpoint averages cold vs. warm samples.
- **Cost.** Each miss books its estimated cost (`llm/pricing.py`) to a `spent`
  counter; each hit books the avoided cost to a `saved` counter. The reported
  reduction is `saved / (spent + saved)`. With explanations/summaries recurring
  across a reading session, a ~30% hit rate yields a ~30% cost reduction.

Counters and latency samples live in Redis so `/metrics` is a live dashboard
(surfaced in the top bar).

## Background citation summaries

Summarizing cited papers is slow (network fetch + LLM), so it must not block the
reader:

1. `POST /citations/summarize` extracts references, creates a job in Redis with
   one key **per citation**, fans out one Celery task per citation, and returns
   `202` immediately with every citation `pending`.
2. Each task (`tasks/citations.py`) runs independently: it marks its slot
   `fetching`, pulls metadata from arXiv/Crossref (`services/sources.py`), marks
   it `summarizing`, calls the LLM (cache-first, same as explanations), and marks
   it `done`. Per-citation keys mean no worker races another on a shared blob.
3. The frontend streams the job over SSE (`/citations/jobs/{id}/stream`), with a
   polling fallback, so each summary appears the moment its task finishes.

## Bring-your-own-key

Keys are provider credentials the user supplies. Two paths:

- **Ephemeral** — the frontend keeps the key in `localStorage` and sends it per
  request via `X-LLM-Key`. Nothing is persisted server-side.
- **Saved** — `PUT /keys` stores the key encrypted (Fernet) in Supabase, one per
  `(user, provider)`. `resolve_key` prefers the header, then the stored key.

The provider layer (`llm/`) is provider-agnostic: Anthropic uses the official
`anthropic` SDK (default model `claude-opus-4-8`); OpenAI and Google are called
over HTTP. Adding a provider is one subclass plus a registry entry.

## Data model

See `supabase/schema.sql`. Six tables — `papers`, `explanations`, `citations`,
`citation_summaries`, `user_api_keys`, `usage_events` — all protected by
row-level security scoped to `auth.uid()`. When Supabase isn't configured the
backend falls back to cache-only / in-memory stores so the full flow still works
locally.

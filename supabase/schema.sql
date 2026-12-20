-- ResearchoMeter schema for Supabase (Postgres).
-- Run in the Supabase SQL editor, or `supabase db push` against a linked project.

create extension if not exists "pgcrypto";

-- ---------------------------------------------------------------------------
-- Papers the user is reading.
-- ---------------------------------------------------------------------------
create table if not exists public.papers (
    id          uuid primary key default gen_random_uuid(),
    user_id     uuid not null references auth.users (id) on delete cascade,
    title       text not null,
    source      text not null default 'text' check (source in ('arxiv', 'upload', 'text')),
    external_id text,                       -- e.g. arXiv id
    content     text not null default '',   -- extracted plain text
    metadata    jsonb not null default '{}'::jsonb,
    created_at  timestamptz not null default now()
);
create index if not exists papers_user_idx on public.papers (user_id, created_at desc);

-- ---------------------------------------------------------------------------
-- Generated, grounded term explanations. Deduplicated by (paper, term,
-- surrounding-context hash, model) so the same selection is never paid for twice.
-- ---------------------------------------------------------------------------
create table if not exists public.explanations (
    id           uuid primary key default gen_random_uuid(),
    paper_id     uuid references public.papers (id) on delete cascade,
    user_id      uuid not null references auth.users (id) on delete cascade,
    term         text not null,
    context_hash text not null,
    context      text not null default '',
    provider     text not null,
    model        text not null,
    explanation  text not null,
    tokens_in    integer not null default 0,
    tokens_out   integer not null default 0,
    created_at   timestamptz not null default now(),
    unique (paper_id, term, context_hash, model)
);
create index if not exists explanations_paper_idx on public.explanations (paper_id);

-- ---------------------------------------------------------------------------
-- Citations discovered in a paper, plus their asynchronously generated
-- summaries. `status` drives the streaming UI.
-- ---------------------------------------------------------------------------
create table if not exists public.citations (
    id          uuid primary key default gen_random_uuid(),
    paper_id    uuid not null references public.papers (id) on delete cascade,
    user_id     uuid not null references auth.users (id) on delete cascade,
    raw         text not null,
    title       text,
    external_id text,
    status      text not null default 'pending'
                check (status in ('pending', 'fetching', 'summarizing', 'done', 'error')),
    error       text,
    created_at  timestamptz not null default now()
);
create index if not exists citations_paper_idx on public.citations (paper_id, created_at);

create table if not exists public.citation_summaries (
    id          uuid primary key default gen_random_uuid(),
    citation_id uuid not null references public.citations (id) on delete cascade,
    provider    text not null,
    model       text not null,
    summary     text not null,
    tokens_in   integer not null default 0,
    tokens_out  integer not null default 0,
    created_at  timestamptz not null default now(),
    unique (citation_id, model)
);

-- ---------------------------------------------------------------------------
-- Bring-your-own-key: encrypted provider keys, one per (user, provider).
-- The ciphertext never leaves the server unencrypted.
-- ---------------------------------------------------------------------------
create table if not exists public.user_api_keys (
    id            uuid primary key default gen_random_uuid(),
    user_id       uuid not null references auth.users (id) on delete cascade,
    provider      text not null,
    encrypted_key text not null,
    label         text,
    created_at    timestamptz not null default now(),
    unique (user_id, provider)
);

-- ---------------------------------------------------------------------------
-- One row per LLM-touching request, used for the cost / cache dashboard.
-- ---------------------------------------------------------------------------
create table if not exists public.usage_events (
    id           uuid primary key default gen_random_uuid(),
    user_id      uuid not null references auth.users (id) on delete cascade,
    kind         text not null check (kind in ('explanation', 'summary')),
    provider     text not null,
    model        text not null,
    cache_hit    boolean not null default false,
    tokens_in    integer not null default 0,
    tokens_out   integer not null default 0,
    est_cost_usd numeric(12, 6) not null default 0,
    latency_ms   integer not null default 0,
    created_at   timestamptz not null default now()
);
create index if not exists usage_user_idx on public.usage_events (user_id, created_at desc);

-- ---------------------------------------------------------------------------
-- Row-level security: every table is scoped to the owning user.
-- ---------------------------------------------------------------------------
do $$
declare t text;
begin
    foreach t in array array[
        'papers', 'explanations', 'citations', 'citation_summaries',
        'user_api_keys', 'usage_events'
    ] loop
        execute format('alter table public.%I enable row level security;', t);
    end loop;
end $$;

-- Owner-scoped policies (citation_summaries is scoped through its parent citation).
create policy "own papers"       on public.papers        for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own explanations" on public.explanations  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own citations"    on public.citations     for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own keys"         on public.user_api_keys for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own usage"        on public.usage_events  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own summaries"    on public.citation_summaries for all using (
    exists (select 1 from public.citations c where c.id = citation_id and c.user_id = auth.uid())
);

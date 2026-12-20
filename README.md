# ResearchoMeter

An open-source research-paper reader. Highlight any term and get a
context-aware explanation **grounded in the paper you're reading**, powered by
the LLM of your choice through a bring-your-own-key (BYOK) system.

> Status: active development. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
> for the design.

## Why

Reading a paper outside your field means constantly context-switching to look
up jargon, and generic search rips you out of the flow. ResearchoMeter keeps you
in the document: select a term, and an explanation appears in a popover —
written against the surrounding text of *this* paper, not the open web.

## Stack

| Layer      | Tech                                      |
| ---------- | ----------------------------------------- |
| Backend    | FastAPI (Python)                          |
| Frontend   | React + Vite + TypeScript                 |
| Database   | Supabase (Postgres + Auth)                |
| Cache      | Redis                                     |
| Jobs       | Celery (Redis broker)                     |
| LLM        | Bring-your-own-key — Anthropic / OpenAI / Google |

More docs land as the subsystems get built.

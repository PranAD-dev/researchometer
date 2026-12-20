"""Pydantic request/response models — the API contract shared with the frontend."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class Provider(str, Enum):
    anthropic = "anthropic"
    openai = "openai"
    google = "google"


# --- Papers -----------------------------------------------------------------
class PaperSource(str, Enum):
    arxiv = "arxiv"
    upload = "upload"
    text = "text"


class PaperCreate(BaseModel):
    title: str | None = None
    source: PaperSource = PaperSource.text
    external_id: str | None = None
    content: str = ""


class Paper(BaseModel):
    id: str
    title: str
    source: PaperSource
    external_id: str | None = None
    content: str = ""
    created_at: str | None = None


# --- Explanations -----------------------------------------------------------
class ExplainRequest(BaseModel):
    term: str = Field(..., min_length=1, max_length=400, description="Highlighted text")
    context: str = Field(
        "",
        max_length=8000,
        description="Surrounding text from the paper that grounds the explanation",
    )
    paper_id: str | None = None
    paper_title: str | None = None
    provider: Provider | None = None
    model: str | None = None


class ExplanationResponse(BaseModel):
    term: str
    explanation: str
    provider: Provider
    model: str
    cached: bool
    latency_ms: int
    tokens_in: int = 0
    tokens_out: int = 0
    est_cost_usd: float = 0.0


# --- Citations --------------------------------------------------------------
class CitationStatus(str, Enum):
    pending = "pending"
    fetching = "fetching"
    summarizing = "summarizing"
    done = "done"
    error = "error"


class CitationSummary(BaseModel):
    summary: str
    provider: Provider
    model: str


class Citation(BaseModel):
    id: str
    raw: str
    title: str | None = None
    external_id: str | None = None
    status: CitationStatus = CitationStatus.pending
    error: str | None = None
    summary: CitationSummary | None = None


class SummarizeCitationsRequest(BaseModel):
    paper_id: str
    citations: list[str] = Field(default_factory=list, description="Raw citation strings")
    provider: Provider | None = None
    model: str | None = None


class CitationJob(BaseModel):
    job_id: str
    paper_id: str
    citations: list[Citation]


# --- BYOK keys --------------------------------------------------------------
class ApiKeyCreate(BaseModel):
    provider: Provider
    api_key: str = Field(..., min_length=8)
    label: str | None = None


class ApiKeyInfo(BaseModel):
    """Key metadata — the secret itself is never returned."""

    provider: Provider
    label: str | None = None
    last4: str
    created_at: str | None = None


# --- Metrics ----------------------------------------------------------------
class MetricsResponse(BaseModel):
    total_requests: int
    cache_hits: int
    cache_misses: int
    hit_rate: float
    est_cost_usd: float
    est_saved_usd: float
    cost_reduction_pct: float
    avg_cold_latency_ms: float
    avg_cached_latency_ms: float

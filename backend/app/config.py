"""Application settings, loaded from the environment."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ResearchoMeter"
    environment: str = "development"
    debug: bool = True
    # Comma-separated string (parsed below) — a plain str avoids pydantic-settings
    # trying to JSON-decode a list env var, which rejects comma-separated values.
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Redis doubles as the cache and the Celery broker/backend.
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl_seconds: int = 60 * 60 * 24 * 7
    celery_broker_url: str | None = None
    celery_result_backend: str | None = None

    # Supabase
    supabase_url: str = ""
    supabase_service_key: str = ""
    supabase_anon_key: str = ""
    supabase_jwt_secret: str = ""

    # BYOK key encryption
    encryption_key: str = ""

    # LLM defaults
    default_provider: str = "anthropic"
    explanation_max_tokens: int = 700
    summary_max_tokens: int = 900

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def broker_url(self) -> str:
        return self.celery_broker_url or self.redis_url

    @property
    def result_backend(self) -> str:
        return self.celery_result_backend or self.redis_url


@lru_cache
def get_settings() -> Settings:
    return Settings()

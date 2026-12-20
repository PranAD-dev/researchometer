"""Celery application — Redis as both broker and result backend."""

from __future__ import annotations

from celery import Celery

from app.config import get_settings

settings = get_settings()

celery = Celery(
    "researchometer",
    broker=settings.broker_url,
    backend=settings.result_backend,
    include=["app.tasks.citations"],
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    task_time_limit=120,
    timezone="UTC",
)

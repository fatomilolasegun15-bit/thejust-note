from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "thejustnote",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.transcription"],
)
celery_app.conf.update(
    task_track_started=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)

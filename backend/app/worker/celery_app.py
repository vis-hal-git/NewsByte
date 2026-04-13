from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

celery_app = Celery(
    "worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.worker.tasks"]
)

celery_app.conf.beat_schedule = {
    "run-ingestion-every-hour": {
        "task": "app.worker.tasks.task_ingest_and_process",
        "schedule": crontab(minute=0, hour='*'),
    },
    "run-delivery-every-morning": {
        "task": "app.worker.tasks.task_send_daily_digest",
        "schedule": crontab(minute=0, hour=8),
    }
}
celery_app.conf.timezone = "UTC"

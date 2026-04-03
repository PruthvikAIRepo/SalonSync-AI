"""
Celery Application Configuration
Sets up the task queue with Redis broker for background job processing.
"""

from celery import Celery
from celery.schedules import crontab

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "salonsync",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone=settings.DEFAULT_TIMEZONE,
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

# Auto-discover tasks
celery_app.autodiscover_tasks(["app.tasks"])

# Periodic tasks (Celery Beat schedule)
celery_app.conf.beat_schedule = {
    # Publish scheduled posts — runs every minute
    "publish-due-posts": {
        "task": "app.tasks.publish_posts.publish_due_posts",
        "schedule": 60.0,  # Every 60 seconds
    },

    # Sync analytics from Meta — runs every hour
    "sync-campaign-analytics": {
        "task": "app.tasks.sync_analytics.sync_all_campaigns",
        "schedule": crontab(minute=0),  # Top of every hour
    },

    # Auto-qualify and follow up with leads — runs every 15 minutes
    "lead-follow-up": {
        "task": "app.tasks.follow_up.process_qualified_leads",
        "schedule": crontab(minute="*/15"),
    },

    # Daily summary report — runs at 9 AM
    "daily-summary": {
        "task": "app.tasks.sync_analytics.generate_daily_summary",
        "schedule": crontab(hour=9, minute=0),
    },
}

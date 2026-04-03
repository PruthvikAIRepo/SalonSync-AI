"""
Celery Tasks — Post Publishing
Handles scheduled content publishing and campaign post queuing.
"""

import asyncio
from app.tasks.celery_app import celery_app
from app.database import async_session


@celery_app.task(name="app.tasks.publish_posts.publish_due_posts")
def publish_due_posts():
    """
    Runs every minute via Celery Beat.
    Finds all posts where scheduled_at <= now and publishes them to Facebook.
    """
    asyncio.run(_publish_due_posts())


async def _publish_due_posts():
    from app.services.scheduler import PostScheduler

    async with async_session() as db:
        scheduler = PostScheduler(db)
        await scheduler.publish_due_posts()
        await db.commit()


@celery_app.task(name="app.tasks.publish_posts.queue_campaign_posts")
def queue_campaign_posts(campaign_id: str):
    """
    Called when a campaign is activated.
    Ensures all scheduled posts for this campaign are queued for publishing.
    """
    asyncio.run(_queue_campaign_posts(campaign_id))


async def _queue_campaign_posts(campaign_id: str):
    from uuid import UUID
    from sqlalchemy import select, update
    from app.models.post import ScheduledPost, PostStatus

    async with async_session() as db:
        await db.execute(
            update(ScheduledPost)
            .where(
                ScheduledPost.campaign_id == UUID(campaign_id),
                ScheduledPost.status == PostStatus.QUEUED,
            )
            .values(status=PostStatus.SCHEDULED)
        )
        await db.commit()


@celery_app.task(
    name="app.tasks.publish_posts.publish_single_post",
    bind=True,
    max_retries=3,
    default_retry_delay=300,
)
def publish_single_post(self, post_id: str):
    """Publish a single post with retry logic."""
    try:
        asyncio.run(_publish_single(post_id))
    except Exception as exc:
        self.retry(exc=exc)


async def _publish_single(post_id: str):
    from uuid import UUID
    from app.services.scheduler import PostScheduler

    async with async_session() as db:
        scheduler = PostScheduler(db)
        await scheduler.publish_immediately(UUID(post_id))
        await db.commit()

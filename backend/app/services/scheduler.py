"""
Post Scheduler Service
Manages the content calendar — scheduling, rescheduling, and publishing posts.
"""

from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.post import ScheduledPost, PostStatus, PostType
from app.schemas.post import PostCreate, PostUpdate
from app.services.meta_api import MetaAPIClient


class PostScheduler:
    """
    Handles content scheduling and publishing.
    Posts are queued in the database and published by Celery workers at the scheduled time.
    Supports immediate publishing for urgent content.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.meta = MetaAPIClient()

    async def schedule(self, business_id: UUID, payload: PostCreate) -> ScheduledPost:
        """Schedule a new post for future publishing."""
        post = ScheduledPost(
            business_id=business_id,
            campaign_id=payload.campaign_id,
            post_type=payload.post_type,
            caption=payload.caption,
            media_url=payload.media_url,
            media_urls=str(payload.media_urls) if payload.media_urls else None,
            hashtags=payload.hashtags,
            scheduled_at=payload.scheduled_at,
            status=PostStatus.SCHEDULED,
        )
        self.db.add(post)
        await self.db.flush()
        await self.db.refresh(post)
        return post

    async def update(self, post_id: UUID, payload: PostUpdate) -> ScheduledPost:
        """Update a scheduled post (reschedule or change content)."""
        result = await self.db.execute(
            select(ScheduledPost).where(ScheduledPost.id == post_id)
        )
        post = result.scalar_one_or_none()
        if not post:
            raise ValueError("Post not found")
        if post.status == PostStatus.PUBLISHED:
            raise ValueError("Cannot edit a published post")

        update_data = payload.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(post, key, value)

        await self.db.flush()
        await self.db.refresh(post)
        return post

    async def publish_immediately(self, post_id: UUID) -> ScheduledPost:
        """Publish a post right now, bypassing the schedule."""
        result = await self.db.execute(
            select(ScheduledPost).where(ScheduledPost.id == post_id)
        )
        post = result.scalar_one_or_none()
        if not post:
            raise ValueError("Post not found")

        return await self._publish(post)

    async def publish_due_posts(self):
        """
        Called by Celery beat every minute.
        Finds all posts due for publishing and publishes them.
        """
        now = datetime.utcnow()
        result = await self.db.execute(
            select(ScheduledPost).where(
                ScheduledPost.status == PostStatus.SCHEDULED,
                ScheduledPost.scheduled_at <= now,
            )
        )
        due_posts = result.scalars().all()

        for post in due_posts:
            try:
                await self._publish(post)
            except Exception as e:
                post.status = PostStatus.FAILED
                post.error_message = str(e)
                post.retry_count += 1

        await self.db.flush()

    async def _publish(self, post: ScheduledPost) -> ScheduledPost:
        """Publish a single post to Facebook via the Graph API."""
        post.status = PostStatus.PUBLISHING

        try:
            full_caption = post.caption or ""
            if post.hashtags:
                full_caption += f"\n\n{post.hashtags}"

            if post.post_type == PostType.PHOTO and post.media_url:
                result = await self.meta.publish_photo(post.media_url, full_caption)
            elif post.post_type == PostType.STORY and post.media_url:
                result = await self.meta.publish_story(post.media_url)
            else:
                result = await self.meta.publish_text_post(full_caption)

            post.meta_post_id = result.get("id") or result.get("post_id")
            post.status = PostStatus.PUBLISHED
            post.published_at = datetime.utcnow()

        except Exception as e:
            post.status = PostStatus.FAILED
            post.error_message = str(e)
            post.retry_count += 1
            raise

        await self.db.flush()
        return post

    async def cancel(self, post_id: UUID):
        """Cancel a scheduled post."""
        result = await self.db.execute(
            select(ScheduledPost).where(ScheduledPost.id == post_id)
        )
        post = result.scalar_one_or_none()
        if not post:
            raise ValueError("Post not found")
        if post.status == PostStatus.PUBLISHED:
            raise ValueError("Cannot cancel a published post")

        post.status = PostStatus.CANCELLED
        await self.db.flush()

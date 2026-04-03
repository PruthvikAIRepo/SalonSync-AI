"""
Scheduled Posts Routes
Manage content calendar — schedule photos, stories, reels for auto-publishing.
"""

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.post import ScheduledPost, PostStatus
from app.schemas.post import PostCreate, PostUpdate, PostResponse
from app.services.scheduler import PostScheduler

router = APIRouter()


@router.post("/", response_model=PostResponse, status_code=201)
async def schedule_post(
    payload: PostCreate,
    business_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Schedule a new post for future publishing.
    Supports photos, videos, stories, reels, carousels, and text posts.
    Posts are automatically published at the scheduled time via Celery.
    """
    scheduler = PostScheduler(db)
    post = await scheduler.schedule(business_id, payload)
    return post


@router.get("/", response_model=list[PostResponse])
async def list_posts(
    business_id: UUID = Query(...),
    status: PostStatus | None = None,
    campaign_id: UUID | None = None,
    limit: int = Query(50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """
    List scheduled posts (content calendar view).
    Filter by status or campaign to see queued, published, or failed posts.
    """
    query = select(ScheduledPost).where(ScheduledPost.business_id == business_id)
    if status:
        query = query.where(ScheduledPost.status == status)
    if campaign_id:
        query = query.where(ScheduledPost.campaign_id == campaign_id)
    query = query.order_by(ScheduledPost.scheduled_at.asc()).limit(limit).offset(offset)

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get details of a scheduled post."""
    result = await db.execute(select(ScheduledPost).where(ScheduledPost.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@router.patch("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: UUID,
    payload: PostUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a scheduled post's content or reschedule it."""
    scheduler = PostScheduler(db)
    post = await scheduler.update(post_id, payload)
    return post


@router.post("/{post_id}/publish-now")
async def publish_now(post_id: UUID, db: AsyncSession = Depends(get_db)):
    """Immediately publish a scheduled post (skip the queue)."""
    scheduler = PostScheduler(db)
    result = await scheduler.publish_immediately(post_id)
    return {"status": "published", "meta_post_id": result.meta_post_id}


@router.delete("/{post_id}", status_code=204)
async def cancel_post(post_id: UUID, db: AsyncSession = Depends(get_db)):
    """Cancel a scheduled post."""
    scheduler = PostScheduler(db)
    await scheduler.cancel(post_id)


@router.post("/generate-caption")
async def generate_caption(
    topic: str = Query(..., description="What the post is about"),
    tone: str = Query("friendly_professional", description="Brand voice tone"),
    include_hashtags: bool = True,
):
    """
    AI-powered caption generator.
    Generates engaging captions with hashtags for salon posts.
    """
    from app.services.ai_engine import AIEngine
    ai = AIEngine()
    caption = await ai.generate_caption(topic, tone, include_hashtags)
    return {"caption": caption}

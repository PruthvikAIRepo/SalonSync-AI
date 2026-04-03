"""Pydantic schemas for Scheduled Post endpoints."""

from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID


class PostCreate(BaseModel):
    campaign_id: UUID | None = None
    post_type: str = "photo"
    caption: str | None = None
    media_url: str | None = None
    media_urls: list[str] | None = None
    hashtags: str | None = None
    scheduled_at: datetime = Field(..., description="When to publish this post")


class PostUpdate(BaseModel):
    caption: str | None = None
    media_url: str | None = None
    scheduled_at: datetime | None = None
    status: str | None = None


class PostResponse(BaseModel):
    id: UUID
    campaign_id: UUID | None
    post_type: str
    caption: str | None
    media_url: str | None
    scheduled_at: datetime
    published_at: datetime | None
    status: str
    meta_post_id: str | None
    ai_generated: bool
    created_at: datetime

    class Config:
        from_attributes = True

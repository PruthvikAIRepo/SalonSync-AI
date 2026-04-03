"""Scheduled Post Model - Content items queued for publishing at specific times."""

import uuid
import enum
from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PostType(str, enum.Enum):
    PHOTO = "photo"
    VIDEO = "video"
    STORY = "story"
    REEL = "reel"
    TEXT = "text"
    CAROUSEL = "carousel"


class PostStatus(str, enum.Enum):
    QUEUED = "queued"
    SCHEDULED = "scheduled"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScheduledPost(Base):
    __tablename__ = "scheduled_posts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False)
    campaign_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id"))

    # Content
    post_type: Mapped[PostType] = mapped_column(Enum(PostType), default=PostType.PHOTO)
    caption: Mapped[str | None] = mapped_column(Text)
    media_url: Mapped[str | None] = mapped_column(Text)
    media_urls: Mapped[str | None] = mapped_column(Text)  # JSON array for carousels
    hashtags: Mapped[str | None] = mapped_column(Text)

    # Scheduling
    scheduled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[PostStatus] = mapped_column(Enum(PostStatus), default=PostStatus.QUEUED)

    # Meta references
    meta_post_id: Mapped[str | None] = mapped_column(String(100))

    # AI-generated flag
    ai_generated: Mapped[bool] = mapped_column(Boolean, default=False)

    # Error tracking
    error_message: Mapped[str | None] = mapped_column(Text)
    retry_count: Mapped[int] = mapped_column(default=0)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    campaign = relationship("Campaign", back_populates="content_items")

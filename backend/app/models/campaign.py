"""Campaign Model - Digital marketing campaigns with content and promotional offers."""

import uuid
import enum
from datetime import datetime
from sqlalchemy import String, Text, Integer, Boolean, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CampaignType(str, enum.Enum):
    AWARENESS = "awareness"
    ENGAGEMENT = "engagement"
    LEAD_GENERATION = "lead_generation"
    CONVERSION = "conversion"
    PROMOTION = "promotion"


class CampaignStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    campaign_type: Mapped[CampaignType] = mapped_column(Enum(CampaignType), default=CampaignType.ENGAGEMENT)
    status: Mapped[CampaignStatus] = mapped_column(Enum(CampaignStatus), default=CampaignStatus.DRAFT)

    # Campaign configuration
    target_audience: Mapped[dict | None] = mapped_column(JSON)
    ai_response_instructions: Mapped[str | None] = mapped_column(Text)
    hashtags: Mapped[str | None] = mapped_column(Text)

    # Promotional offer
    offer_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    offer_title: Mapped[str | None] = mapped_column(String(255))
    offer_description: Mapped[str | None] = mapped_column(Text)
    offer_discount_percent: Mapped[int | None] = mapped_column(Integer)
    offer_coupon_code: Mapped[str | None] = mapped_column(String(50))
    offer_banner_url: Mapped[str | None] = mapped_column(Text)
    offer_valid_until: Mapped[datetime | None] = mapped_column(DateTime)

    # Schedule
    start_date: Mapped[datetime | None] = mapped_column(DateTime)
    end_date: Mapped[datetime | None] = mapped_column(DateTime)

    # Meta references
    meta_campaign_id: Mapped[str | None] = mapped_column(String(100))

    # Metrics (cached from Meta Insights)
    total_reach: Mapped[int] = mapped_column(Integer, default=0)
    total_impressions: Mapped[int] = mapped_column(Integer, default=0)
    total_engagements: Mapped[int] = mapped_column(Integer, default=0)
    total_leads: Mapped[int] = mapped_column(Integer, default=0)
    total_conversions: Mapped[int] = mapped_column(Integer, default=0)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    business = relationship("Business", back_populates="campaigns")
    content_items = relationship("ScheduledPost", back_populates="campaign", lazy="selectin")
    leads = relationship("Lead", back_populates="campaign", lazy="selectin")

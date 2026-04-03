"""Pydantic schemas for Campaign endpoints."""

from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID


class CampaignCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    campaign_type: str = "engagement"
    target_audience: dict | None = None
    ai_response_instructions: str | None = None
    hashtags: str | None = None

    # Promotional offer
    offer_enabled: bool = False
    offer_title: str | None = None
    offer_description: str | None = None
    offer_discount_percent: int | None = Field(None, ge=1, le=100)
    offer_coupon_code: str | None = None
    offer_banner_url: str | None = None
    offer_valid_until: datetime | None = None

    # Schedule
    start_date: datetime | None = None
    end_date: datetime | None = None


class CampaignUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: str | None = None
    offer_enabled: bool | None = None
    offer_title: str | None = None
    offer_discount_percent: int | None = None
    offer_coupon_code: str | None = None
    ai_response_instructions: str | None = None


class CampaignResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    campaign_type: str
    status: str
    offer_enabled: bool
    offer_title: str | None
    offer_discount_percent: int | None
    offer_coupon_code: str | None
    total_reach: int
    total_impressions: int
    total_engagements: int
    total_leads: int
    total_conversions: int
    start_date: datetime | None
    end_date: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class CampaignAnalytics(BaseModel):
    campaign_id: UUID
    campaign_name: str
    reach: int
    impressions: int
    engagements: int
    leads_generated: int
    conversions: int
    conversion_rate: float
    engagement_rate: float
    top_performing_post: dict | None = None

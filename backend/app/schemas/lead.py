"""Pydantic schemas for Lead Management endpoints."""

from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class LeadResponse(BaseModel):
    id: UUID
    campaign_id: UUID | None
    facebook_user_id: str
    facebook_name: str | None
    score: int
    status: str
    email: str | None
    phone: str | None
    preferred_service: str | None
    notes: str | None
    offer_sent_at: datetime | None
    converted_at: datetime | None
    first_interaction_at: datetime
    last_interaction_at: datetime
    interaction_count: int = 0

    class Config:
        from_attributes = True


class LeadUpdate(BaseModel):
    status: str | None = None
    notes: str | None = None
    preferred_service: str | None = None
    email: str | None = None
    phone: str | None = None


class LeadConvert(BaseModel):
    service_booked: str | None = None
    notes: str | None = None


class InteractionResponse(BaseModel):
    id: UUID
    interaction_type: str
    content: str | None
    score_awarded: int
    ai_response: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    id: UUID
    lead_id: UUID
    thread_id: str | None
    messages: dict | None
    ai_summary: str | None
    detected_intent: str | None
    booking_requested: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_leads: int
    new_leads_today: int
    qualified_leads: int
    converted_leads: int
    conversion_rate: float
    average_lead_score: float
    top_campaigns: list[dict]

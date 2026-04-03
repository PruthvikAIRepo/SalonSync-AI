"""Lead Model - Tracks users who interact with campaigns and their conversion journey."""

import uuid
import enum
from datetime import datetime
from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class LeadStatus(str, enum.Enum):
    NEW = "new"
    ENGAGED = "engaged"
    QUALIFIED = "qualified"
    OFFER_SENT = "offer_sent"
    CONVERTED = "converted"
    LOST = "lost"


class InteractionType(str, enum.Enum):
    LIKE = "like"
    COMMENT = "comment"
    MESSAGE = "message"
    SHARE = "share"
    REACTION = "reaction"
    STORY_REPLY = "story_reply"
    AD_CLICK = "ad_click"
    FORM_SUBMIT = "form_submit"


# Scoring weights for each interaction type
INTERACTION_SCORES = {
    InteractionType.LIKE: 1,
    InteractionType.REACTION: 1,
    InteractionType.SHARE: 2,
    InteractionType.COMMENT: 3,
    InteractionType.STORY_REPLY: 4,
    InteractionType.MESSAGE: 5,
    InteractionType.AD_CLICK: 5,
    InteractionType.FORM_SUBMIT: 10,
}


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False)
    campaign_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id"))

    # User info (from Facebook)
    facebook_user_id: Mapped[str] = mapped_column(String(100), nullable=False)
    facebook_name: Mapped[str | None] = mapped_column(String(255))
    profile_url: Mapped[str | None] = mapped_column(Text)

    # Lead scoring
    score: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[LeadStatus] = mapped_column(Enum(LeadStatus), default=LeadStatus.NEW)

    # Contact info (collected via conversation)
    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50))
    preferred_service: Mapped[str | None] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text)

    # Offer tracking
    offer_sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    offer_coupon_code: Mapped[str | None] = mapped_column(String(50))
    converted_at: Mapped[datetime | None] = mapped_column(DateTime)

    # Timestamps
    first_interaction_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_interaction_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    campaign = relationship("Campaign", back_populates="leads")
    interactions = relationship("Interaction", back_populates="lead", lazy="selectin")
    conversations = relationship("Conversation", back_populates="lead", lazy="selectin")


class Interaction(Base):
    __tablename__ = "interactions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("leads.id"), nullable=False)
    campaign_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id"))

    interaction_type: Mapped[InteractionType] = mapped_column(Enum(InteractionType), nullable=False)
    content: Mapped[str | None] = mapped_column(Text)  # Comment text or message text
    meta_object_id: Mapped[str | None] = mapped_column(String(100))  # Post ID, comment ID, etc.
    score_awarded: Mapped[int] = mapped_column(Integer, default=0)

    # AI response
    ai_response: Mapped[str | None] = mapped_column(Text)
    ai_responded_at: Mapped[datetime | None] = mapped_column(DateTime)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    lead = relationship("Lead", back_populates="interactions")


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("leads.id"), nullable=False)
    business_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False)

    # Messenger thread
    thread_id: Mapped[str | None] = mapped_column(String(100))
    messages: Mapped[dict | None] = mapped_column(JSON)  # Full conversation history

    # AI context
    ai_summary: Mapped[str | None] = mapped_column(Text)
    detected_intent: Mapped[str | None] = mapped_column(String(100))
    booking_requested: Mapped[bool] = mapped_column(default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    lead = relationship("Lead", back_populates="conversations")

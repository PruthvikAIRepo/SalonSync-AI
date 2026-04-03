"""Business Account Model - Stores salon business information and Meta credentials."""

import uuid
from datetime import datetime
from sqlalchemy import String, Text, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Business(Base):
    __tablename__ = "businesses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    industry: Mapped[str] = mapped_column(String(100), default="salon")

    # Meta integration
    facebook_page_id: Mapped[str | None] = mapped_column(String(100))
    page_access_token: Mapped[str | None] = mapped_column(Text)
    ad_account_id: Mapped[str | None] = mapped_column(String(100))
    pixel_id: Mapped[str | None] = mapped_column(String(100))

    # Business settings
    timezone: Mapped[str] = mapped_column(String(50), default="Asia/Kolkata")
    auto_reply_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    ai_tone: Mapped[str] = mapped_column(String(50), default="friendly_professional")
    ai_instructions: Mapped[str | None] = mapped_column(Text)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    campaigns = relationship("Campaign", back_populates="business", lazy="selectin")

"""
Lead Manager Service
Handles lead creation from interactions, scoring, qualification, offer delivery, and conversion.
"""

from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.config import get_settings
from app.models.lead import Lead, LeadStatus, Interaction, InteractionType, INTERACTION_SCORES
from app.models.campaign import Campaign
from app.schemas.lead import LeadUpdate, LeadConvert, DashboardStats

settings = get_settings()


class LeadManager:
    """
    Manages the lead lifecycle:
    Interaction → Lead Created → Scored → Qualified → Offer Sent → Converted
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_interaction(
        self,
        business_id: UUID,
        facebook_user_id: str,
        interaction_type: InteractionType,
        campaign_id: UUID | None = None,
        content: str | None = None,
        meta_object_id: str | None = None,
        facebook_name: str | None = None,
    ) -> tuple[Lead, Interaction]:
        """
        Record a user interaction and update/create the associated lead.
        This is called by the webhook processor whenever a user interacts
        with campaign content (comments, messages, reactions, etc.).
        """
        # Find or create lead
        lead = await self._get_or_create_lead(
            business_id, facebook_user_id, campaign_id, facebook_name
        )

        # Calculate score for this interaction
        score = INTERACTION_SCORES.get(interaction_type, 1)

        # Create interaction record
        interaction = Interaction(
            lead_id=lead.id,
            campaign_id=campaign_id,
            interaction_type=interaction_type,
            content=content,
            meta_object_id=meta_object_id,
            score_awarded=score,
        )
        self.db.add(interaction)

        # Update lead score and status
        lead.score += score
        lead.last_interaction_at = datetime.utcnow()

        # Auto-qualify leads that hit the threshold
        if lead.score >= settings.DEFAULT_LEAD_SCORE_THRESHOLD and lead.status == LeadStatus.NEW:
            lead.status = LeadStatus.QUALIFIED

        elif lead.status == LeadStatus.NEW and lead.score >= 3:
            lead.status = LeadStatus.ENGAGED

        await self.db.flush()
        return lead, interaction

    async def send_promotional_offer(self, lead_id: UUID, campaign_id: UUID) -> dict:
        """
        Send a promotional offer to a qualified lead via Messenger.
        Uses the campaign's offer details (banner, discount, coupon code).
        """
        result = await self.db.execute(select(Lead).where(Lead.id == lead_id))
        lead = result.scalar_one_or_none()
        if not lead:
            raise ValueError("Lead not found")

        campaign_result = await self.db.execute(
            select(Campaign).where(Campaign.id == campaign_id)
        )
        campaign = campaign_result.scalar_one_or_none()
        if not campaign or not campaign.offer_enabled:
            raise ValueError("Campaign has no active offer")

        # Send offer via Messenger
        from app.services.meta_api import MetaAPIClient
        meta = MetaAPIClient()

        await meta.send_template_message(
            recipient_id=lead.facebook_user_id,
            title=campaign.offer_title or f"{campaign.offer_discount_percent}% OFF!",
            subtitle=campaign.offer_description or "Limited time offer — book now!",
            image_url=campaign.offer_banner_url or "",
            button_text="Book Now",
            button_url=f"https://m.me/{settings.META_PAGE_ID}?ref=offer_{campaign.offer_coupon_code}",
        )

        # Update lead status
        lead.status = LeadStatus.OFFER_SENT
        lead.offer_sent_at = datetime.utcnow()
        lead.offer_coupon_code = campaign.offer_coupon_code
        await self.db.flush()

        return {
            "status": "offer_sent",
            "lead_id": str(lead.id),
            "offer": campaign.offer_title,
            "coupon_code": campaign.offer_coupon_code,
        }

    async def convert_lead(self, lead_id: UUID, payload: LeadConvert) -> Lead:
        """
        Mark a lead as converted and fire a conversion event to Meta.
        Called when a customer books an appointment or completes a purchase.
        """
        result = await self.db.execute(select(Lead).where(Lead.id == lead_id))
        lead = result.scalar_one_or_none()
        if not lead:
            raise ValueError("Lead not found")

        lead.status = LeadStatus.CONVERTED
        lead.converted_at = datetime.utcnow()
        if payload.notes:
            lead.notes = payload.notes
        if payload.service_booked:
            lead.preferred_service = payload.service_booked

        # Fire conversion event to Meta Conversions API
        from app.services.meta_api import MetaAPIClient
        meta = MetaAPIClient()

        await meta.track_conversion(
            event_name="Lead",
            user_data={"external_id": str(lead.id)},
            custom_data={
                "lead_source": "facebook_campaign",
                "campaign_id": str(lead.campaign_id) if lead.campaign_id else None,
                "service": payload.service_booked,
            },
        )

        await self.db.flush()
        return lead

    async def update_lead(self, lead_id: UUID, payload: LeadUpdate) -> Lead:
        """Update lead fields (status, notes, contact info)."""
        result = await self.db.execute(select(Lead).where(Lead.id == lead_id))
        lead = result.scalar_one_or_none()
        if not lead:
            raise ValueError("Lead not found")

        update_data = payload.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(lead, key, value)

        await self.db.flush()
        await self.db.refresh(lead)
        return lead

    async def get_dashboard_stats(self, business_id: UUID) -> DashboardStats:
        """Aggregate lead statistics for the dashboard."""
        base_query = select(func.count(Lead.id)).where(Lead.business_id == business_id)

        total = (await self.db.execute(base_query)).scalar() or 0
        qualified = (await self.db.execute(
            base_query.where(Lead.status == LeadStatus.QUALIFIED)
        )).scalar() or 0
        converted = (await self.db.execute(
            base_query.where(Lead.status == LeadStatus.CONVERTED)
        )).scalar() or 0

        avg_score = (await self.db.execute(
            select(func.avg(Lead.score)).where(Lead.business_id == business_id)
        )).scalar() or 0

        conversion_rate = (converted / total * 100) if total > 0 else 0

        return DashboardStats(
            total_leads=total,
            new_leads_today=0,  # Computed from date filter in production
            qualified_leads=qualified,
            converted_leads=converted,
            conversion_rate=round(conversion_rate, 2),
            average_lead_score=round(float(avg_score), 1),
            top_campaigns=[],  # Populated from campaign analytics
        )

    async def _get_or_create_lead(
        self,
        business_id: UUID,
        facebook_user_id: str,
        campaign_id: UUID | None,
        facebook_name: str | None,
    ) -> Lead:
        """Find existing lead or create a new one."""
        result = await self.db.execute(
            select(Lead).where(
                Lead.business_id == business_id,
                Lead.facebook_user_id == facebook_user_id,
            )
        )
        lead = result.scalar_one_or_none()

        if not lead:
            lead = Lead(
                business_id=business_id,
                campaign_id=campaign_id,
                facebook_user_id=facebook_user_id,
                facebook_name=facebook_name,
            )
            self.db.add(lead)
            await self.db.flush()

        return lead

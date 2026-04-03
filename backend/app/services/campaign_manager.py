"""
Campaign Manager Service
Business logic for creating, managing, and tracking digital marketing campaigns.
"""

from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.campaign import Campaign, CampaignStatus
from app.models.lead import Lead, Interaction
from app.schemas.campaign import CampaignCreate, CampaignUpdate, CampaignAnalytics


class CampaignManager:
    """Handles campaign lifecycle — creation, activation, analytics, and archival."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_campaign(self, business_id: UUID, payload: CampaignCreate) -> Campaign:
        """Create a new campaign with optional promotional offer."""
        campaign = Campaign(
            business_id=business_id,
            name=payload.name,
            description=payload.description,
            campaign_type=payload.campaign_type,
            target_audience=payload.target_audience,
            ai_response_instructions=payload.ai_response_instructions,
            hashtags=payload.hashtags,
            offer_enabled=payload.offer_enabled,
            offer_title=payload.offer_title,
            offer_description=payload.offer_description,
            offer_discount_percent=payload.offer_discount_percent,
            offer_coupon_code=payload.offer_coupon_code,
            offer_banner_url=payload.offer_banner_url,
            offer_valid_until=payload.offer_valid_until,
            start_date=payload.start_date,
            end_date=payload.end_date,
        )
        self.db.add(campaign)
        await self.db.flush()
        await self.db.refresh(campaign)
        return campaign

    async def update_campaign(self, campaign_id: UUID, payload: CampaignUpdate) -> Campaign:
        """Update campaign fields."""
        result = await self.db.execute(select(Campaign).where(Campaign.id == campaign_id))
        campaign = result.scalar_one_or_none()
        if not campaign:
            raise ValueError("Campaign not found")

        update_data = payload.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(campaign, key, value)

        await self.db.flush()
        await self.db.refresh(campaign)
        return campaign

    async def activate_campaign(self, campaign_id: UUID) -> Campaign:
        """
        Activate a campaign.
        - Sets status to ACTIVE
        - Enables webhook processing for this campaign's posts
        - Queues scheduled content for publishing
        """
        result = await self.db.execute(select(Campaign).where(Campaign.id == campaign_id))
        campaign = result.scalar_one_or_none()
        if not campaign:
            raise ValueError("Campaign not found")

        campaign.status = CampaignStatus.ACTIVE
        await self.db.flush()

        # Trigger scheduled posts queue (via Celery)
        from app.tasks.publish_posts import queue_campaign_posts
        queue_campaign_posts.delay(str(campaign_id))

        return campaign

    async def pause_campaign(self, campaign_id: UUID) -> Campaign:
        """Pause an active campaign."""
        result = await self.db.execute(select(Campaign).where(Campaign.id == campaign_id))
        campaign = result.scalar_one_or_none()
        if not campaign:
            raise ValueError("Campaign not found")

        campaign.status = CampaignStatus.PAUSED
        await self.db.flush()
        return campaign

    async def get_analytics(self, campaign_id: UUID) -> CampaignAnalytics:
        """Calculate campaign analytics from interaction data."""
        result = await self.db.execute(select(Campaign).where(Campaign.id == campaign_id))
        campaign = result.scalar_one_or_none()
        if not campaign:
            raise ValueError("Campaign not found")

        # Count leads by status
        lead_count = await self.db.execute(
            select(func.count(Lead.id)).where(Lead.campaign_id == campaign_id)
        )
        total_leads = lead_count.scalar() or 0

        converted_count = await self.db.execute(
            select(func.count(Lead.id)).where(
                Lead.campaign_id == campaign_id,
                Lead.status == "converted",
            )
        )
        conversions = converted_count.scalar() or 0

        # Count interactions
        interaction_count = await self.db.execute(
            select(func.count(Interaction.id)).where(Interaction.campaign_id == campaign_id)
        )
        engagements = interaction_count.scalar() or 0

        conversion_rate = (conversions / total_leads * 100) if total_leads > 0 else 0
        engagement_rate = (engagements / campaign.total_reach * 100) if campaign.total_reach > 0 else 0

        return CampaignAnalytics(
            campaign_id=campaign.id,
            campaign_name=campaign.name,
            reach=campaign.total_reach,
            impressions=campaign.total_impressions,
            engagements=engagements,
            leads_generated=total_leads,
            conversions=conversions,
            conversion_rate=round(conversion_rate, 2),
            engagement_rate=round(engagement_rate, 2),
        )

    async def archive_campaign(self, campaign_id: UUID):
        """Soft-delete a campaign by setting status to ARCHIVED."""
        result = await self.db.execute(select(Campaign).where(Campaign.id == campaign_id))
        campaign = result.scalar_one_or_none()
        if not campaign:
            raise ValueError("Campaign not found")

        campaign.status = CampaignStatus.ARCHIVED
        await self.db.flush()

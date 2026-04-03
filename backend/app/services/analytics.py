"""
Analytics Service
Aggregates data from campaigns, leads, and interactions for dashboard views.
"""

from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.campaign import Campaign
from app.models.lead import Lead, LeadStatus, Interaction
from app.models.post import ScheduledPost, PostStatus


class AnalyticsService:
    """Provides aggregated analytics for the admin dashboard."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_overview(self, business_id: UUID, since: datetime) -> dict:
        """Business-wide overview metrics."""
        # Total campaigns
        campaigns = (await self.db.execute(
            select(func.count(Campaign.id)).where(Campaign.business_id == business_id)
        )).scalar() or 0

        active_campaigns = (await self.db.execute(
            select(func.count(Campaign.id)).where(
                Campaign.business_id == business_id,
                Campaign.status == "active",
            )
        )).scalar() or 0

        # Lead stats
        total_leads = (await self.db.execute(
            select(func.count(Lead.id)).where(
                Lead.business_id == business_id,
                Lead.created_at >= since,
            )
        )).scalar() or 0

        converted = (await self.db.execute(
            select(func.count(Lead.id)).where(
                Lead.business_id == business_id,
                Lead.status == LeadStatus.CONVERTED,
                Lead.converted_at >= since,
            )
        )).scalar() or 0

        # Posts
        published_posts = (await self.db.execute(
            select(func.count(ScheduledPost.id)).where(
                ScheduledPost.business_id == business_id,
                ScheduledPost.status == PostStatus.PUBLISHED,
                ScheduledPost.published_at >= since,
            )
        )).scalar() or 0

        # Interactions
        total_interactions = (await self.db.execute(
            select(func.count(Interaction.id)).where(
                Interaction.created_at >= since,
            )
        )).scalar() or 0

        conversion_rate = (converted / total_leads * 100) if total_leads > 0 else 0

        return {
            "total_campaigns": campaigns,
            "active_campaigns": active_campaigns,
            "total_leads": total_leads,
            "converted_leads": converted,
            "conversion_rate": round(conversion_rate, 2),
            "published_posts": published_posts,
            "total_interactions": total_interactions,
            "period_days": (datetime.utcnow() - since).days,
        }

    async def get_campaign_performance(self, campaign_id: UUID, since: datetime) -> dict:
        """Detailed performance metrics for a single campaign."""
        result = await self.db.execute(select(Campaign).where(Campaign.id == campaign_id))
        campaign = result.scalar_one_or_none()
        if not campaign:
            raise ValueError("Campaign not found")

        leads = (await self.db.execute(
            select(func.count(Lead.id)).where(Lead.campaign_id == campaign_id)
        )).scalar() or 0

        converted = (await self.db.execute(
            select(func.count(Lead.id)).where(
                Lead.campaign_id == campaign_id,
                Lead.status == LeadStatus.CONVERTED,
            )
        )).scalar() or 0

        interactions = (await self.db.execute(
            select(func.count(Interaction.id)).where(Interaction.campaign_id == campaign_id)
        )).scalar() or 0

        return {
            "campaign_id": str(campaign.id),
            "campaign_name": campaign.name,
            "status": campaign.status.value if hasattr(campaign.status, 'value') else campaign.status,
            "reach": campaign.total_reach,
            "impressions": campaign.total_impressions,
            "engagements": interactions,
            "leads": leads,
            "conversions": converted,
            "conversion_rate": round((converted / leads * 100) if leads > 0 else 0, 2),
            "offer_active": campaign.offer_enabled,
        }

    async def get_engagement_timeline(
        self, business_id: UUID, since: datetime, granularity: str
    ) -> list[dict]:
        """Time-series engagement data for chart rendering."""
        # In production, this would use date_trunc for proper grouping
        result = await self.db.execute(
            select(
                func.date(Interaction.created_at).label("date"),
                func.count(Interaction.id).label("interactions"),
            )
            .where(Interaction.created_at >= since)
            .group_by(func.date(Interaction.created_at))
            .order_by(func.date(Interaction.created_at))
        )
        rows = result.all()
        return [{"date": str(row.date), "interactions": row.interactions} for row in rows]

    async def get_top_content(self, business_id: UUID, limit: int) -> list[dict]:
        """Top performing posts by engagement."""
        result = await self.db.execute(
            select(ScheduledPost)
            .where(
                ScheduledPost.business_id == business_id,
                ScheduledPost.status == PostStatus.PUBLISHED,
            )
            .order_by(ScheduledPost.published_at.desc())
            .limit(limit)
        )
        posts = result.scalars().all()
        return [
            {
                "post_id": str(p.id),
                "caption": p.caption[:100] if p.caption else "",
                "post_type": p.post_type.value if hasattr(p.post_type, 'value') else p.post_type,
                "published_at": str(p.published_at),
            }
            for p in posts
        ]

    async def get_lead_funnel(self, business_id: UUID, campaign_id: UUID | None) -> dict:
        """Lead conversion funnel data."""
        base = select(func.count(Lead.id)).where(Lead.business_id == business_id)
        if campaign_id:
            base = base.where(Lead.campaign_id == campaign_id)

        total = (await self.db.execute(base)).scalar() or 0
        engaged = (await self.db.execute(
            base.where(Lead.score >= 3)
        )).scalar() or 0
        qualified = (await self.db.execute(
            base.where(Lead.status.in_([LeadStatus.QUALIFIED, LeadStatus.OFFER_SENT, LeadStatus.CONVERTED]))
        )).scalar() or 0
        offer_sent = (await self.db.execute(
            base.where(Lead.status.in_([LeadStatus.OFFER_SENT, LeadStatus.CONVERTED]))
        )).scalar() or 0
        converted = (await self.db.execute(
            base.where(Lead.status == LeadStatus.CONVERTED)
        )).scalar() or 0

        return {
            "funnel": [
                {"stage": "Total Leads", "count": total},
                {"stage": "Engaged", "count": engaged},
                {"stage": "Qualified", "count": qualified},
                {"stage": "Offer Sent", "count": offer_sent},
                {"stage": "Converted", "count": converted},
            ]
        }

    async def get_ai_performance(self, business_id: UUID, since: datetime) -> dict:
        """AI engine performance — response rate, outcomes."""
        total_interactions = (await self.db.execute(
            select(func.count(Interaction.id)).where(Interaction.created_at >= since)
        )).scalar() or 0

        ai_responded = (await self.db.execute(
            select(func.count(Interaction.id)).where(
                Interaction.created_at >= since,
                Interaction.ai_response.is_not(None),
            )
        )).scalar() or 0

        response_rate = (ai_responded / total_interactions * 100) if total_interactions > 0 else 0

        return {
            "total_interactions": total_interactions,
            "ai_responses": ai_responded,
            "response_rate": round(response_rate, 2),
            "period_since": str(since),
        }

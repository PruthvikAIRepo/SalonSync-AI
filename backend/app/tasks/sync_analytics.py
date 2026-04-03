"""
Celery Tasks — Analytics Sync
Periodically fetches campaign insights from Meta and updates local metrics.
"""

import asyncio
from app.tasks.celery_app import celery_app
from app.database import async_session


@celery_app.task(name="app.tasks.sync_analytics.sync_all_campaigns")
def sync_all_campaigns():
    """
    Runs every hour via Celery Beat.
    Fetches latest insights from Meta for all active campaigns
    and updates cached metrics in the database.
    """
    asyncio.run(_sync_all_campaigns())


async def _sync_all_campaigns():
    from sqlalchemy import select
    from app.models.campaign import Campaign, CampaignStatus
    from app.services.meta_api import MetaAPIClient

    meta = MetaAPIClient()

    async with async_session() as db:
        result = await db.execute(
            select(Campaign).where(Campaign.status == CampaignStatus.ACTIVE)
        )
        campaigns = result.scalars().all()

        for campaign in campaigns:
            if not campaign.meta_campaign_id:
                continue

            try:
                # Fetch insights from Meta Marketing API
                insights = await meta.get_page_insights(
                    metrics=["page_impressions", "page_engaged_users", "page_post_engagements"],
                    period="day",
                )

                # Update cached metrics
                data = insights.get("data", [])
                for metric in data:
                    name = metric.get("name")
                    values = metric.get("values", [{}])
                    value = values[-1].get("value", 0) if values else 0

                    if name == "page_impressions":
                        campaign.total_impressions = value
                    elif name == "page_post_engagements":
                        campaign.total_engagements = value

            except Exception:
                continue  # Log error in production, don't break the loop

        await db.commit()


@celery_app.task(name="app.tasks.sync_analytics.generate_daily_summary")
def generate_daily_summary():
    """
    Runs daily at 9 AM.
    Generates a summary of yesterday's activity and can send it via email/Messenger.
    """
    asyncio.run(_generate_daily_summary())


async def _generate_daily_summary():
    from datetime import datetime, timedelta
    from sqlalchemy import select, func
    from app.models.lead import Lead, Interaction
    from app.models.post import ScheduledPost, PostStatus

    async with async_session() as db:
        yesterday = datetime.utcnow() - timedelta(days=1)

        new_leads = (await db.execute(
            select(func.count(Lead.id)).where(Lead.created_at >= yesterday)
        )).scalar() or 0

        interactions = (await db.execute(
            select(func.count(Interaction.id)).where(Interaction.created_at >= yesterday)
        )).scalar() or 0

        published = (await db.execute(
            select(func.count(ScheduledPost.id)).where(
                ScheduledPost.status == PostStatus.PUBLISHED,
                ScheduledPost.published_at >= yesterday,
            )
        )).scalar() or 0

        summary = {
            "date": str(yesterday.date()),
            "new_leads": new_leads,
            "total_interactions": interactions,
            "posts_published": published,
        }

        # In production: send via email, Messenger, or store for dashboard
        return summary

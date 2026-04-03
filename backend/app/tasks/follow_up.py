"""
Celery Tasks — Lead Follow-Up
Automatically qualifies and follows up with leads based on their score and activity.
"""

import asyncio
from app.tasks.celery_app import celery_app
from app.database import async_session


@celery_app.task(name="app.tasks.follow_up.process_qualified_leads")
def process_qualified_leads():
    """
    Runs every 15 minutes via Celery Beat.
    Finds leads that have reached the qualification threshold
    and sends them promotional offers automatically.
    """
    asyncio.run(_process_qualified_leads())


async def _process_qualified_leads():
    from sqlalchemy import select
    from app.models.lead import Lead, LeadStatus
    from app.services.lead_manager import LeadManager
    from app.services.ai_engine import AIEngine
    from app.config import get_settings

    settings = get_settings()
    ai = AIEngine()

    async with async_session() as db:
        # Find qualified leads who haven't received an offer yet
        result = await db.execute(
            select(Lead).where(
                Lead.status == LeadStatus.QUALIFIED,
                Lead.score >= settings.DEFAULT_LEAD_SCORE_THRESHOLD,
                Lead.offer_sent_at.is_(None),
                Lead.campaign_id.is_not(None),
            )
        )
        leads = result.scalars().all()

        lead_manager = LeadManager(db)

        for lead in leads:
            try:
                # AI validates qualification before sending offer
                qualification = await ai.qualify_lead(
                    interaction_history=[],  # Load interaction history in production
                    lead_score=lead.score,
                )

                if qualification["recommended_action"] in ("send_offer", "start_conversation"):
                    await lead_manager.send_promotional_offer(lead.id, lead.campaign_id)

            except Exception:
                continue  # Log and continue with next lead

        await db.commit()

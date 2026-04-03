"""
Celery Tasks — Webhook Event Processing
Handles AI response generation and lead tracking for incoming Facebook events.
These tasks are triggered by the webhook handler and run asynchronously.
"""

import asyncio
from app.tasks.celery_app import celery_app
from app.database import async_session


@celery_app.task(name="app.tasks.process_webhook.process_message_task")
def process_message_task(sender_id: str, text: str, event: dict):
    """
    Process incoming Messenger message.
    1. Record interaction and update lead score
    2. Generate AI response using conversation history
    3. Send reply via Messenger API
    4. Check if lead qualifies for promotional offer
    """
    asyncio.run(_process_message(sender_id, text, event))


async def _process_message(sender_id: str, text: str, event: dict):
    from app.services.ai_engine import AIEngine
    from app.services.meta_api import MetaAPIClient
    from app.services.lead_manager import LeadManager
    from app.models.lead import InteractionType
    from app.config import get_settings

    settings = get_settings()
    ai = AIEngine()
    meta = MetaAPIClient()

    async with async_session() as db:
        lead_manager = LeadManager(db)

        # Record the interaction
        lead, interaction = await lead_manager.record_interaction(
            business_id=None,  # Resolved from page ID in production
            facebook_user_id=sender_id,
            interaction_type=InteractionType.MESSAGE,
            content=text,
        )

        # Generate AI response
        ai_result = await ai.generate_messenger_response(
            user_message=text,
            conversation_history=None,  # Load from DB in production
        )

        # Send reply
        await meta.send_message(sender_id, ai_result["response"])

        # Update interaction with AI response
        interaction.ai_response = ai_result["response"]

        # If booking intent detected, send offer
        if ai_result.get("booking_ready") and lead.status != "offer_sent":
            # Trigger offer sending task
            send_offer_if_qualified.delay(str(lead.id))

        await db.commit()


@celery_app.task(name="app.tasks.process_webhook.process_comment_task")
def process_comment_task(
    comment_id: str,
    message: str,
    sender_id: str,
    sender_name: str,
    post_id: str,
):
    """
    Process comment on a campaign post.
    1. Record interaction
    2. Generate AI reply
    3. Post reply to the comment
    """
    asyncio.run(_process_comment(comment_id, message, sender_id, sender_name, post_id))


async def _process_comment(
    comment_id: str,
    message: str,
    sender_id: str,
    sender_name: str,
    post_id: str,
):
    from app.services.ai_engine import AIEngine
    from app.services.meta_api import MetaAPIClient
    from app.services.lead_manager import LeadManager
    from app.models.lead import InteractionType

    ai = AIEngine()
    meta = MetaAPIClient()

    async with async_session() as db:
        lead_manager = LeadManager(db)

        # Record interaction
        lead, interaction = await lead_manager.record_interaction(
            business_id=None,
            facebook_user_id=sender_id,
            interaction_type=InteractionType.COMMENT,
            content=message,
            meta_object_id=comment_id,
            facebook_name=sender_name,
        )

        # Generate AI reply
        reply = await ai.generate_comment_reply(
            comment_text=message,
            post_context=f"Post ID: {post_id}",
        )

        # Post reply to Facebook
        await meta.reply_to_comment(comment_id, reply)

        # Track AI response
        interaction.ai_response = reply

        await db.commit()


@celery_app.task(name="app.tasks.process_webhook.process_reaction_task")
def process_reaction_task(sender_id: str, sender_name: str, post_id: str):
    """Track reactions/likes as low-score interactions."""
    asyncio.run(_process_reaction(sender_id, sender_name, post_id))


async def _process_reaction(sender_id: str, sender_name: str, post_id: str):
    from app.services.lead_manager import LeadManager
    from app.models.lead import InteractionType

    async with async_session() as db:
        lead_manager = LeadManager(db)
        await lead_manager.record_interaction(
            business_id=None,
            facebook_user_id=sender_id,
            interaction_type=InteractionType.REACTION,
            meta_object_id=post_id,
            facebook_name=sender_name,
        )
        await db.commit()


@celery_app.task(name="app.tasks.process_webhook.process_lead_form_task")
def process_lead_form_task(leadgen_id: str, page_id: str):
    """Process Lead Ad form submission — fetch data and create qualified lead."""
    asyncio.run(_process_lead_form(leadgen_id, page_id))


async def _process_lead_form(leadgen_id: str, page_id: str):
    from app.services.meta_api import MetaAPIClient
    from app.services.lead_manager import LeadManager
    from app.models.lead import InteractionType

    meta = MetaAPIClient()

    # Fetch lead form data from Meta
    # lead_data = await meta.get_lead_form_data(leadgen_id)
    # In production, parse and create lead with contact info

    pass  # Implementation depends on lead form field configuration


@celery_app.task(name="app.tasks.process_webhook.process_mention_task")
def process_mention_task(sender_id: str, post_id: str):
    """Acknowledge page mentions."""
    pass  # Thank the user for the mention


@celery_app.task(name="app.tasks.process_webhook.send_offer_if_qualified")
def send_offer_if_qualified(lead_id: str):
    """Check lead qualification and send promotional offer if ready."""
    asyncio.run(_send_offer_if_qualified(lead_id))


async def _send_offer_if_qualified(lead_id: str):
    from uuid import UUID
    from app.services.lead_manager import LeadManager
    from app.services.ai_engine import AIEngine
    from sqlalchemy import select
    from app.models.lead import Lead

    async with async_session() as db:
        result = await db.execute(select(Lead).where(Lead.id == UUID(lead_id)))
        lead = result.scalar_one_or_none()
        if not lead or not lead.campaign_id:
            return

        lead_manager = LeadManager(db)
        ai = AIEngine()

        # AI qualifies the lead
        qualification = await ai.qualify_lead(
            interaction_history=[],  # Load from DB
            lead_score=lead.score,
        )

        if qualification["recommended_action"] == "send_offer":
            await lead_manager.send_promotional_offer(lead.id, lead.campaign_id)

        await db.commit()

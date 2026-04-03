"""
Webhook Processor
Handles incoming Facebook webhook events — routes them to the AI engine
and lead manager for automated responses and tracking.
"""

from uuid import UUID

from app.config import get_settings
from app.services.ai_engine import AIEngine
from app.services.meta_api import MetaAPIClient

settings = get_settings()


class WebhookProcessor:
    """
    Processes real-time events from Facebook webhooks.
    Each event type (message, comment, reaction, lead form) is handled differently.
    Heavy processing is offloaded to Celery tasks.
    """

    def __init__(self):
        self.ai = AIEngine()
        self.meta = MetaAPIClient()

    async def handle_message(self, event: dict):
        """
        Process incoming Messenger message.
        Flow: Receive → AI generates response → Send reply → Track interaction
        """
        sender_id = event.get("sender", {}).get("id")
        message = event.get("message", {})
        text = message.get("text", "")

        if not sender_id or sender_id == settings.META_PAGE_ID:
            return  # Ignore messages from our own page

        # Offload to Celery for async processing
        from app.tasks.process_webhook import process_message_task
        process_message_task.delay(sender_id, text, event)

    async def handle_feed_event(self, value: dict):
        """
        Process feed events (comments, reactions on posts).
        Flow: Detect event type → AI generates reply → Post reply → Track lead
        """
        item = value.get("item")
        verb = value.get("verb")

        if item == "comment" and verb in ("add", "edited"):
            comment_id = value.get("comment_id")
            message = value.get("message", "")
            sender_id = value.get("from", {}).get("id")
            sender_name = value.get("from", {}).get("name")
            post_id = value.get("post_id")

            if sender_id == settings.META_PAGE_ID:
                return  # Don't reply to our own comments

            # Offload to Celery
            from app.tasks.process_webhook import process_comment_task
            process_comment_task.delay(
                comment_id=comment_id,
                message=message,
                sender_id=sender_id,
                sender_name=sender_name,
                post_id=post_id,
            )

        elif item == "reaction" or item == "like":
            sender_id = value.get("from", {}).get("id")
            sender_name = value.get("from", {}).get("name")
            post_id = value.get("post_id")

            from app.tasks.process_webhook import process_reaction_task
            process_reaction_task.delay(
                sender_id=sender_id,
                sender_name=sender_name,
                post_id=post_id,
            )

    async def handle_lead_form(self, value: dict):
        """
        Process lead form submissions from Facebook Lead Ads.
        Retrieves form data and creates a qualified lead.
        """
        leadgen_id = value.get("leadgen_id")
        page_id = value.get("page_id")

        from app.tasks.process_webhook import process_lead_form_task
        process_lead_form_task.delay(leadgen_id=leadgen_id, page_id=page_id)

    async def handle_mention(self, value: dict):
        """Process page mentions — acknowledge and thank the user."""
        sender_id = value.get("sender_id")
        post_id = value.get("post_id")

        from app.tasks.process_webhook import process_mention_task
        process_mention_task.delay(sender_id=sender_id, post_id=post_id)

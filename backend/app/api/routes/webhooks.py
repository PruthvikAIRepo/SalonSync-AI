"""
Meta Webhook Routes
Receives real-time events from Facebook — comments, messages, reactions.
Processes them through the AI engine for automated responses.
"""

import hashlib
import hmac
from fastapi import APIRouter, Request, HTTPException, Query

from app.config import get_settings
from app.services.webhook_processor import WebhookProcessor

router = APIRouter()
settings = get_settings()
processor = WebhookProcessor()


@router.get("/meta")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    """
    Webhook verification endpoint.
    Meta sends a GET request to verify your callback URL during setup.
    """
    if hub_mode == "subscribe" and hub_verify_token == settings.META_VERIFY_TOKEN:
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("/meta")
async def receive_webhook(request: Request):
    """
    Receive real-time events from Facebook.

    Events handled:
    - feed: Post comments, reactions
    - messages: Messenger conversations
    - messaging_postbacks: Button clicks
    - leadgen: Lead form submissions
    - mention: Page mentions

    Each event is validated, then processed asynchronously via Celery
    to keep response time under Meta's 5-second requirement.
    """
    body = await request.body()

    # Verify webhook signature (HMAC-SHA256)
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not _verify_signature(body, signature):
        raise HTTPException(status_code=403, detail="Invalid signature")

    payload = await request.json()

    if payload.get("object") != "page":
        raise HTTPException(status_code=400, detail="Unsupported object type")

    # Process each entry asynchronously (offload to Celery)
    for entry in payload.get("entry", []):
        # Handle messaging events (Messenger)
        for messaging_event in entry.get("messaging", []):
            await processor.handle_message(messaging_event)

        # Handle feed events (comments, reactions)
        for change in entry.get("changes", []):
            field = change.get("field")
            if field == "feed":
                await processor.handle_feed_event(change.get("value", {}))
            elif field == "leadgen":
                await processor.handle_lead_form(change.get("value", {}))
            elif field == "mention":
                await processor.handle_mention(change.get("value", {}))

    return {"status": "ok"}


def _verify_signature(body: bytes, signature: str) -> bool:
    """Verify the X-Hub-Signature-256 header using the app secret."""
    if not signature:
        return False
    expected = "sha256=" + hmac.new(
        settings.META_APP_SECRET.encode(),
        body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)

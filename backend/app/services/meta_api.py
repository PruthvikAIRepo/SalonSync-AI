"""
Meta Graph API Client
Handles all communication with Facebook's Graph API, Marketing API, and Messenger Platform.
"""

import httpx
from datetime import datetime

from app.config import get_settings

settings = get_settings()


class MetaAPIClient:
    """
    Unified client for Meta's APIs.
    Handles authentication, posting, messaging, campaign management, and insights.
    """

    def __init__(self, page_access_token: str | None = None):
        self.base_url = f"{settings.META_GRAPH_URL}/{settings.META_API_VERSION}"
        self.page_token = page_access_token or settings.META_PAGE_ACCESS_TOKEN
        self.page_id = settings.META_PAGE_ID

    def _headers(self):
        return {"Authorization": f"Bearer {self.page_token}"}

    # ──────────────────────────────────────────────
    #  OAUTH & TOKEN MANAGEMENT
    # ──────────────────────────────────────────────

    async def exchange_code_for_token(self, code: str, redirect_uri: str) -> str:
        """Exchange OAuth authorization code for a short-lived user access token."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/oauth/access_token",
                params={
                    "client_id": settings.META_APP_ID,
                    "client_secret": settings.META_APP_SECRET,
                    "redirect_uri": redirect_uri,
                    "code": code,
                },
            )
            resp.raise_for_status()
            return resp.json()["access_token"]

    async def get_long_lived_token(self, short_lived_token: str) -> str:
        """Exchange short-lived token for a long-lived token (60 days)."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/oauth/access_token",
                params={
                    "grant_type": "fb_exchange_token",
                    "client_id": settings.META_APP_ID,
                    "client_secret": settings.META_APP_SECRET,
                    "fb_exchange_token": short_lived_token,
                },
            )
            resp.raise_for_status()
            return resp.json()["access_token"]

    async def get_page_access_token(self, long_lived_user_token: str) -> dict:
        """Get a never-expiring page access token from a long-lived user token."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/me/accounts",
                params={"access_token": long_lived_user_token},
            )
            resp.raise_for_status()
            pages = resp.json().get("data", [])
            if not pages:
                raise ValueError("No pages found for this user")

            page = pages[0]  # Use first page, or let caller select
            return {
                "page_id": page["id"],
                "page_name": page["name"],
                "access_token": page["access_token"],
            }

    async def get_user_pages(self, user_access_token: str) -> list[dict]:
        """List all pages a user manages."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/me/accounts",
                params={
                    "access_token": user_access_token,
                    "fields": "id,name,category,access_token,picture",
                },
            )
            resp.raise_for_status()
            return resp.json().get("data", [])

    async def debug_token(self, token: str) -> dict:
        """Verify token validity and permissions."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/debug_token",
                params={
                    "input_token": token,
                    "access_token": f"{settings.META_APP_ID}|{settings.META_APP_SECRET}",
                },
            )
            resp.raise_for_status()
            return resp.json().get("data", {})

    # ──────────────────────────────────────────────
    #  POSTING CONTENT
    # ──────────────────────────────────────────────

    async def publish_text_post(self, message: str) -> dict:
        """Publish a text post to the page feed."""
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/{self.page_id}/feed",
                headers=self._headers(),
                data={"message": message},
            )
            resp.raise_for_status()
            return resp.json()

    async def publish_photo(self, photo_url: str, caption: str = "") -> dict:
        """Publish a photo post. Accepts a public URL or pre-uploaded photo."""
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/{self.page_id}/photos",
                headers=self._headers(),
                data={"url": photo_url, "caption": caption},
            )
            resp.raise_for_status()
            return resp.json()

    async def publish_story(self, photo_url: str) -> dict:
        """Publish a photo story (ephemeral, 24-hour)."""
        # Step 1: Upload photo as unpublished
        async with httpx.AsyncClient() as client:
            upload_resp = await client.post(
                f"{self.base_url}/{self.page_id}/photos",
                headers=self._headers(),
                data={"url": photo_url, "published": "false"},
            )
            upload_resp.raise_for_status()
            photo_id = upload_resp.json()["id"]

            # Step 2: Create story from uploaded photo
            resp = await client.post(
                f"{self.base_url}/{self.page_id}/photo_stories",
                headers=self._headers(),
                data={"photo_id": photo_id},
            )
            resp.raise_for_status()
            return resp.json()

    async def schedule_post(
        self,
        message: str,
        scheduled_time: datetime,
        photo_url: str | None = None,
    ) -> dict:
        """Schedule a post for future publishing (10 min to 75 days ahead)."""
        timestamp = int(scheduled_time.timestamp())
        data = {
            "message": message,
            "published": "false",
            "scheduled_publish_time": timestamp,
        }

        endpoint = f"{self.base_url}/{self.page_id}/feed"
        if photo_url:
            data["url"] = photo_url
            endpoint = f"{self.base_url}/{self.page_id}/photos"
            data["caption"] = data.pop("message")

        async with httpx.AsyncClient() as client:
            resp = await client.post(endpoint, headers=self._headers(), data=data)
            resp.raise_for_status()
            return resp.json()

    # ──────────────────────────────────────────────
    #  MESSENGER
    # ──────────────────────────────────────────────

    async def send_message(self, recipient_id: str, text: str) -> dict:
        """Send a text message via Messenger (within 24-hour window)."""
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/{self.page_id}/messages",
                headers=self._headers(),
                json={
                    "recipient": {"id": recipient_id},
                    "messaging_type": "RESPONSE",
                    "message": {"text": text},
                },
            )
            resp.raise_for_status()
            return resp.json()

    async def send_template_message(
        self,
        recipient_id: str,
        title: str,
        subtitle: str,
        image_url: str,
        button_text: str,
        button_url: str,
    ) -> dict:
        """
        Send a rich template message (e.g., promotional banner with CTA).
        Perfect for sending discount offers with a "Book Now" button.
        """
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/{self.page_id}/messages",
                headers=self._headers(),
                json={
                    "recipient": {"id": recipient_id},
                    "messaging_type": "RESPONSE",
                    "message": {
                        "attachment": {
                            "type": "template",
                            "payload": {
                                "template_type": "generic",
                                "elements": [
                                    {
                                        "title": title,
                                        "subtitle": subtitle,
                                        "image_url": image_url,
                                        "buttons": [
                                            {
                                                "type": "web_url",
                                                "url": button_url,
                                                "title": button_text,
                                            }
                                        ],
                                    }
                                ],
                            },
                        }
                    },
                },
            )
            resp.raise_for_status()
            return resp.json()

    async def reply_to_comment(self, comment_id: str, message: str) -> dict:
        """Reply to a comment on a page post."""
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/{comment_id}/comments",
                headers=self._headers(),
                data={"message": message},
            )
            resp.raise_for_status()
            return resp.json()

    # ──────────────────────────────────────────────
    #  INSIGHTS & ANALYTICS
    # ──────────────────────────────────────────────

    async def get_page_insights(self, metrics: list[str], period: str = "day") -> dict:
        """Fetch page-level insights (reach, impressions, engagement)."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/{self.page_id}/insights",
                headers=self._headers(),
                params={"metric": ",".join(metrics), "period": period},
            )
            resp.raise_for_status()
            return resp.json()

    async def get_post_insights(self, post_id: str) -> dict:
        """Fetch insights for a specific post."""
        metrics = "post_impressions,post_engaged_users,post_clicks,post_reactions_by_type_total"
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/{post_id}/insights",
                headers=self._headers(),
                params={"metric": metrics},
            )
            resp.raise_for_status()
            return resp.json()

    # ──────────────────────────────────────────────
    #  CONVERSIONS API
    # ──────────────────────────────────────────────

    async def track_conversion(
        self,
        event_name: str,
        user_data: dict,
        custom_data: dict | None = None,
    ) -> dict:
        """
        Send a server-side conversion event to Meta Conversions API.
        Used for tracking lead conversions (e.g., appointment booked).
        """
        import hashlib
        import time

        # Hash PII fields as required by Meta
        hashed_user_data = {}
        for key in ["em", "ph", "fn", "ln"]:
            if key in user_data:
                hashed_user_data[key] = [
                    hashlib.sha256(user_data[key].lower().encode()).hexdigest()
                ]
        if "external_id" in user_data:
            hashed_user_data["external_id"] = [user_data["external_id"]]

        payload = {
            "data": [
                {
                    "event_name": event_name,
                    "event_time": int(time.time()),
                    "action_source": "website",
                    "user_data": hashed_user_data,
                    "custom_data": custom_data or {},
                }
            ],
        }

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/{settings.META_PIXEL_ID}/events",
                headers=self._headers(),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()

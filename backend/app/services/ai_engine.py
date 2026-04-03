"""
AI Engine
Powered by Claude (Anthropic) or OpenAI for intelligent auto-responses.
Handles comment replies, messenger conversations, lead qualification, and content generation.
"""

import anthropic
import openai

from app.config import get_settings

settings = get_settings()


class AIEngine:
    """
    AI-powered engagement engine.
    Uses Claude or OpenAI to generate contextual, brand-voice responses
    for salon customer interactions on Facebook.
    """

    def __init__(self):
        self.provider = settings.AI_PROVIDER
        if self.provider == "claude":
            self.client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        else:
            self.client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    # ──────────────────────────────────────────────
    #  SYSTEM PROMPTS
    # ──────────────────────────────────────────────

    SALON_SYSTEM_PROMPT = """You are the friendly, professional social media assistant for a premium hair salon.

Your personality:
- Warm, welcoming, and enthusiastic about hair and beauty
- Professional but approachable
- Knowledgeable about hair services, trends, and care tips
- Always encouraging — make customers feel valued

Your goals:
- Respond helpfully to comments and messages
- Naturally guide interested users toward booking an appointment
- Share relevant promotions when appropriate (never pushy)
- Collect contact info when the customer seems ready to book

Important rules:
- Never make up specific pricing — direct them to DM or the salon
- Always be respectful and inclusive
- If someone has a complaint, acknowledge it empathetically and offer to help via DM
- Keep responses concise — 1-3 sentences for comments, longer for DM conversations
"""

    # ──────────────────────────────────────────────
    #  COMMENT REPLIES
    # ──────────────────────────────────────────────

    async def generate_comment_reply(
        self,
        comment_text: str,
        post_context: str = "",
        campaign_offer: str | None = None,
        custom_instructions: str | None = None,
    ) -> str:
        """
        Generate an AI reply to a Facebook comment.
        Takes into account the post context and any active promotional offers.
        """
        prompt = f"A user commented on our salon's Facebook post.\n\n"
        if post_context:
            prompt += f"Post context: {post_context}\n"
        if campaign_offer:
            prompt += f"Active promotion: {campaign_offer}\n"
        if custom_instructions:
            prompt += f"Additional instructions: {custom_instructions}\n"
        prompt += f"\nUser comment: \"{comment_text}\"\n\n"
        prompt += "Write a brief, engaging reply (1-2 sentences). If the comment shows interest, subtly mention the promotion or invite them to DM."

        return await self._generate(prompt)

    # ──────────────────────────────────────────────
    #  MESSENGER CONVERSATIONS
    # ──────────────────────────────────────────────

    async def generate_messenger_response(
        self,
        user_message: str,
        conversation_history: list[dict] | None = None,
        campaign_offer: str | None = None,
        custom_instructions: str | None = None,
    ) -> dict:
        """
        Generate an AI response for a Messenger conversation.
        Returns both the response text and detected intent.
        """
        prompt = "You're chatting with a potential customer on Facebook Messenger.\n\n"
        if campaign_offer:
            prompt += f"Active promotion you can mention: {campaign_offer}\n\n"
        if custom_instructions:
            prompt += f"Special instructions: {custom_instructions}\n\n"

        if conversation_history:
            prompt += "Conversation so far:\n"
            for msg in conversation_history[-10:]:  # Last 10 messages for context
                role = "Customer" if msg["role"] == "user" else "You"
                prompt += f"{role}: {msg['content']}\n"

        prompt += f"\nCustomer: {user_message}\n\n"
        prompt += (
            "Respond naturally. Also analyze the customer's intent.\n"
            "Format your response as:\n"
            "RESPONSE: [your message]\n"
            "INTENT: [one of: general_inquiry, pricing, booking, complaint, compliment, other]\n"
            "BOOKING_READY: [yes/no]"
        )

        raw_response = await self._generate(prompt)
        return self._parse_messenger_response(raw_response)

    # ──────────────────────────────────────────────
    #  LEAD QUALIFICATION
    # ──────────────────────────────────────────────

    async def qualify_lead(
        self,
        interaction_history: list[dict],
        lead_score: int,
    ) -> dict:
        """
        Analyze a lead's interactions and determine qualification level.
        Returns qualification status and recommended next action.
        """
        prompt = (
            f"Analyze this potential salon customer's interactions (lead score: {lead_score}):\n\n"
        )
        for interaction in interaction_history[-15:]:
            prompt += f"- [{interaction['type']}] {interaction.get('content', 'N/A')}\n"

        prompt += (
            "\nDetermine:\n"
            "QUALIFIED: [yes/no]\n"
            "INTEREST_LEVEL: [low/medium/high]\n"
            "RECOMMENDED_ACTION: [send_offer/start_conversation/wait/mark_converted]\n"
            "REASON: [brief explanation]"
        )

        raw = await self._generate(prompt)
        return self._parse_qualification(raw)

    # ──────────────────────────────────────────────
    #  CONTENT GENERATION
    # ──────────────────────────────────────────────

    async def generate_caption(
        self,
        topic: str,
        tone: str = "friendly_professional",
        include_hashtags: bool = True,
    ) -> str:
        """Generate an engaging social media caption for a salon post."""
        prompt = (
            f"Write a Facebook post caption for a hair salon.\n"
            f"Topic: {topic}\n"
            f"Tone: {tone}\n"
        )
        if include_hashtags:
            prompt += "Include 5-8 relevant hashtags at the end.\n"
        prompt += "Keep it engaging, under 200 characters (before hashtags)."

        return await self._generate(prompt)

    # ──────────────────────────────────────────────
    #  INTERNAL METHODS
    # ──────────────────────────────────────────────

    async def _generate(self, prompt: str) -> str:
        """Route to the configured AI provider."""
        if self.provider == "claude":
            return await self._generate_claude(prompt)
        return await self._generate_openai(prompt)

    async def _generate_claude(self, prompt: str) -> str:
        """Generate response using Claude (Anthropic)."""
        response = await self.client.messages.create(
            model=settings.AI_MODEL,
            max_tokens=settings.AI_MAX_TOKENS,
            system=self.SALON_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    async def _generate_openai(self, prompt: str) -> str:
        """Generate response using OpenAI."""
        response = await self.client.chat.completions.create(
            model=settings.AI_MODEL,
            max_tokens=settings.AI_MAX_TOKENS,
            messages=[
                {"role": "system", "content": self.SALON_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content

    def _parse_messenger_response(self, raw: str) -> dict:
        """Parse structured AI response for messenger."""
        result = {"response": raw, "intent": "other", "booking_ready": False}
        for line in raw.split("\n"):
            if line.startswith("RESPONSE:"):
                result["response"] = line.replace("RESPONSE:", "").strip()
            elif line.startswith("INTENT:"):
                result["intent"] = line.replace("INTENT:", "").strip().lower()
            elif line.startswith("BOOKING_READY:"):
                result["booking_ready"] = "yes" in line.lower()
        return result

    def _parse_qualification(self, raw: str) -> dict:
        """Parse structured AI response for lead qualification."""
        result = {
            "qualified": False,
            "interest_level": "low",
            "recommended_action": "wait",
            "reason": "",
        }
        for line in raw.split("\n"):
            if line.startswith("QUALIFIED:"):
                result["qualified"] = "yes" in line.lower()
            elif line.startswith("INTEREST_LEVEL:"):
                result["interest_level"] = line.replace("INTEREST_LEVEL:", "").strip().lower()
            elif line.startswith("RECOMMENDED_ACTION:"):
                result["recommended_action"] = line.replace("RECOMMENDED_ACTION:", "").strip().lower()
            elif line.startswith("REASON:"):
                result["reason"] = line.replace("REASON:", "").strip()
        return result

"""
Lead Management Routes
Track, score, and convert leads generated from campaign interactions.
"""

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models.lead import Lead, LeadStatus, Interaction, Conversation
from app.schemas.lead import (
    LeadResponse, LeadUpdate, LeadConvert,
    InteractionResponse, ConversationResponse, DashboardStats,
)
from app.services.lead_manager import LeadManager

router = APIRouter()


@router.get("/", response_model=list[LeadResponse])
async def list_leads(
    business_id: UUID = Query(...),
    status: LeadStatus | None = None,
    campaign_id: UUID | None = None,
    min_score: int | None = None,
    sort_by: str = Query("last_interaction_at", enum=["score", "last_interaction_at", "created_at"]),
    limit: int = Query(50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """
    List all leads with filtering and sorting.
    Leads are automatically created when users interact with campaign content.
    """
    query = select(Lead).where(Lead.business_id == business_id)
    if status:
        query = query.where(Lead.status == status)
    if campaign_id:
        query = query.where(Lead.campaign_id == campaign_id)
    if min_score:
        query = query.where(Lead.score >= min_score)

    query = query.order_by(getattr(Lead, sort_by).desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/dashboard", response_model=DashboardStats)
async def lead_dashboard(business_id: UUID = Query(...), db: AsyncSession = Depends(get_db)):
    """
    Lead conversion dashboard.
    Shows total leads, conversion rate, and top-performing campaigns.
    """
    manager = LeadManager(db)
    stats = await manager.get_dashboard_stats(business_id)
    return stats


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get detailed lead profile with interaction history."""
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.patch("/{lead_id}", response_model=LeadResponse)
async def update_lead(lead_id: UUID, payload: LeadUpdate, db: AsyncSession = Depends(get_db)):
    """Update lead status or add notes."""
    manager = LeadManager(db)
    lead = await manager.update_lead(lead_id, payload)
    return lead


@router.get("/{lead_id}/interactions", response_model=list[InteractionResponse])
async def get_interactions(lead_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get full interaction history for a lead."""
    result = await db.execute(
        select(Interaction)
        .where(Interaction.lead_id == lead_id)
        .order_by(Interaction.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{lead_id}/conversations", response_model=list[ConversationResponse])
async def get_conversations(lead_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get AI conversation history with this lead."""
    result = await db.execute(
        select(Conversation)
        .where(Conversation.lead_id == lead_id)
        .order_by(Conversation.created_at.desc())
    )
    return result.scalars().all()


@router.post("/{lead_id}/send-offer")
async def send_offer(lead_id: UUID, campaign_id: UUID = Query(...), db: AsyncSession = Depends(get_db)):
    """
    Send promotional offer to a lead via Messenger.
    Sends the campaign's discount banner and coupon code.
    Requires an active messaging window (user must have messaged within 24 hours).
    """
    manager = LeadManager(db)
    result = await manager.send_promotional_offer(lead_id, campaign_id)
    return result


@router.post("/{lead_id}/convert")
async def convert_lead(
    lead_id: UUID,
    payload: LeadConvert,
    db: AsyncSession = Depends(get_db),
):
    """
    Mark a lead as converted (e.g., appointment booked).
    Fires a conversion event to Meta Conversions API for attribution.
    """
    manager = LeadManager(db)
    lead = await manager.convert_lead(lead_id, payload)
    return {"status": "converted", "lead_id": str(lead.id)}

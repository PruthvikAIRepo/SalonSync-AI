"""
Campaign Routes
CRUD operations for digital marketing campaigns with promotional offers.
"""

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models.campaign import Campaign, CampaignStatus
from app.schemas.campaign import CampaignCreate, CampaignUpdate, CampaignResponse, CampaignAnalytics
from app.services.campaign_manager import CampaignManager

router = APIRouter()


@router.post("/", response_model=CampaignResponse, status_code=201)
async def create_campaign(
    payload: CampaignCreate,
    business_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new digital campaign.
    Optionally attach a promotional offer (discount banner, coupon code).
    """
    manager = CampaignManager(db)
    campaign = await manager.create_campaign(business_id, payload)
    return campaign


@router.get("/", response_model=list[CampaignResponse])
async def list_campaigns(
    business_id: UUID = Query(...),
    status: CampaignStatus | None = None,
    limit: int = Query(20, le=100),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List all campaigns for a business, optionally filtered by status."""
    query = select(Campaign).where(Campaign.business_id == business_id)
    if status:
        query = query.where(Campaign.status == status)
    query = query.order_by(Campaign.created_at.desc()).limit(limit).offset(offset)

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get campaign details including metrics."""
    result = await db.execute(select(Campaign).where(Campaign.id == campaign_id))
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.patch("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: UUID,
    payload: CampaignUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update campaign settings, status, or promotional offer."""
    manager = CampaignManager(db)
    campaign = await manager.update_campaign(campaign_id, payload)
    return campaign


@router.post("/{campaign_id}/activate")
async def activate_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """
    Activate a campaign.
    This starts tracking interactions and enables AI auto-responses.
    Scheduled posts will begin publishing at their designated times.
    """
    manager = CampaignManager(db)
    campaign = await manager.activate_campaign(campaign_id)
    return {"status": "activated", "campaign_id": str(campaign.id)}


@router.post("/{campaign_id}/pause")
async def pause_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Pause an active campaign. Stops auto-responses and scheduled posts."""
    manager = CampaignManager(db)
    await manager.pause_campaign(campaign_id)
    return {"status": "paused", "campaign_id": str(campaign_id)}


@router.get("/{campaign_id}/analytics", response_model=CampaignAnalytics)
async def get_campaign_analytics(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get detailed analytics for a campaign including engagement and conversion rates."""
    manager = CampaignManager(db)
    analytics = await manager.get_analytics(campaign_id)
    return analytics


@router.delete("/{campaign_id}", status_code=204)
async def delete_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Archive a campaign (soft delete)."""
    manager = CampaignManager(db)
    await manager.archive_campaign(campaign_id)

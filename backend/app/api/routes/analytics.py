"""
Analytics Routes
Dashboard data, campaign performance, and engagement metrics.
"""

from uuid import UUID
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.analytics import AnalyticsService

router = APIRouter()


@router.get("/overview")
async def get_overview(
    business_id: UUID = Query(...),
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """
    Business-wide analytics overview.
    Returns key metrics for the dashboard homepage.
    """
    service = AnalyticsService(db)
    since = datetime.utcnow() - timedelta(days=days)
    overview = await service.get_overview(business_id, since)
    return overview


@router.get("/campaigns/{campaign_id}/performance")
async def campaign_performance(
    campaign_id: UUID,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """
    Detailed campaign performance metrics.
    Includes reach, impressions, engagement rate, lead funnel, and conversion data.
    """
    service = AnalyticsService(db)
    since = datetime.utcnow() - timedelta(days=days)
    performance = await service.get_campaign_performance(campaign_id, since)
    return performance


@router.get("/engagement-timeline")
async def engagement_timeline(
    business_id: UUID = Query(...),
    days: int = Query(30, ge=1, le=90),
    granularity: str = Query("daily", enum=["hourly", "daily", "weekly"]),
    db: AsyncSession = Depends(get_db),
):
    """
    Engagement over time — chart data for the dashboard.
    Returns data points with timestamp, interactions, leads, and conversions.
    """
    service = AnalyticsService(db)
    since = datetime.utcnow() - timedelta(days=days)
    timeline = await service.get_engagement_timeline(business_id, since, granularity)
    return {"timeline": timeline}


@router.get("/top-content")
async def top_content(
    business_id: UUID = Query(...),
    limit: int = Query(10, le=50),
    db: AsyncSession = Depends(get_db),
):
    """
    Top performing content items ranked by engagement.
    Helps identify what type of posts resonate with the audience.
    """
    service = AnalyticsService(db)
    top = await service.get_top_content(business_id, limit)
    return {"content": top}


@router.get("/lead-funnel")
async def lead_funnel(
    business_id: UUID = Query(...),
    campaign_id: UUID | None = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Lead conversion funnel.
    Shows: Total Interactions -> Leads -> Qualified -> Offer Sent -> Converted
    """
    service = AnalyticsService(db)
    funnel = await service.get_lead_funnel(business_id, campaign_id)
    return funnel


@router.get("/ai-performance")
async def ai_performance(
    business_id: UUID = Query(...),
    days: int = Query(30, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
):
    """
    AI engine performance metrics.
    Shows response rates, average response time, and conversation outcomes.
    """
    service = AnalyticsService(db)
    since = datetime.utcnow() - timedelta(days=days)
    ai_stats = await service.get_ai_performance(business_id, since)
    return ai_stats

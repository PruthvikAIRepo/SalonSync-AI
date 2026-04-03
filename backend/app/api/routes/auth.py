"""
Authentication Routes
Handles Facebook OAuth flow and token management for business pages.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.config import get_settings
from app.services.meta_api import MetaAPIClient

router = APIRouter()
settings = get_settings()
meta_client = MetaAPIClient()


class OAuthCallbackResponse(BaseModel):
    access_token: str
    page_id: str
    page_name: str
    token_type: str = "page_access_token"
    expires: str = "never"


@router.get("/facebook/login-url")
async def get_login_url(redirect_uri: str = Query(...)):
    """
    Generate Facebook OAuth login URL.
    The client redirects the user to this URL to authorize the app.
    """
    scopes = [
        "pages_manage_posts",
        "pages_read_engagement",
        "pages_read_user_content",
        "pages_messaging",
        "pages_manage_metadata",
        "ads_management",
        "ads_read",
        "leads_retrieval",
        "business_management",
    ]
    login_url = (
        f"https://www.facebook.com/{settings.META_API_VERSION}/dialog/oauth"
        f"?client_id={settings.META_APP_ID}"
        f"&redirect_uri={redirect_uri}"
        f"&scope={','.join(scopes)}"
        f"&response_type=code"
    )
    return {"login_url": login_url}


@router.get("/facebook/callback")
async def facebook_callback(code: str = Query(...), redirect_uri: str = Query(...)):
    """
    Handle Facebook OAuth callback.
    Exchanges code for access token, then gets a long-lived page token.
    """
    try:
        # Step 1: Exchange code for short-lived user token
        user_token = await meta_client.exchange_code_for_token(code, redirect_uri)

        # Step 2: Exchange for long-lived user token (60 days)
        long_lived_token = await meta_client.get_long_lived_token(user_token)

        # Step 3: Get page access token (never expires when derived from long-lived token)
        page_info = await meta_client.get_page_access_token(long_lived_token)

        return OAuthCallbackResponse(
            access_token=page_info["access_token"],
            page_id=page_info["page_id"],
            page_name=page_info["page_name"],
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth failed: {str(e)}")


@router.get("/facebook/pages")
async def list_pages(user_access_token: str = Query(...)):
    """List all Facebook pages the user manages."""
    try:
        pages = await meta_client.get_user_pages(user_access_token)
        return {"pages": pages}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/facebook/verify-token")
async def verify_token(page_access_token: str):
    """Verify that a page access token is valid and has required permissions."""
    try:
        token_info = await meta_client.debug_token(page_access_token)
        return {"valid": True, "token_info": token_info}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

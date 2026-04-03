"""
Application Configuration
Loads environment variables and provides typed settings across the application.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # --- Application ---
    APP_NAME: str = "SalonSync AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production"
    API_PREFIX: str = "/api/v1"

    # --- Database ---
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/salonsync"

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379/0"

    # --- Meta / Facebook ---
    META_APP_ID: str = ""
    META_APP_SECRET: str = ""
    META_VERIFY_TOKEN: str = ""
    META_PAGE_ACCESS_TOKEN: str = ""
    META_PAGE_ID: str = ""
    META_PIXEL_ID: str = ""
    META_AD_ACCOUNT_ID: str = ""
    META_API_VERSION: str = "v21.0"
    META_GRAPH_URL: str = "https://graph.facebook.com"

    # --- AI Engine ---
    AI_PROVIDER: str = "claude"  # "claude" or "openai"
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    AI_MODEL: str = "claude-sonnet-4-20250514"
    AI_MAX_TOKENS: int = 1024

    # --- Celery ---
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # --- CORS ---
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # --- Business Defaults ---
    DEFAULT_LEAD_SCORE_THRESHOLD: int = 15
    DEFAULT_TIMEZONE: str = "Asia/Kolkata"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()

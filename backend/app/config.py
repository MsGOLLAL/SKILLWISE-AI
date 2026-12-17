"""Application configuration loaded from environment variables."""

import os
from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Render sets this to the public https:// address of the service
RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")


def _database_url() -> str:
    """Read DATABASE_URL; hosted PostgreSQL URLs are switched to the psycopg 3 driver."""
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        return f"sqlite:///{(BASE_DIR / 'skillwise.db').as_posix()}"
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


class Settings:
    """Centralized configuration for SkillWise AI backend."""

    APP_NAME: str = "SkillWise AI"
    APP_SECRET_KEY: str = os.getenv("APP_SECRET_KEY", "dev-insecure-secret-key-change-me")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_HOURS: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_HOURS", "24"))
    REMEMBER_ME_EXPIRE_DAYS: int = int(os.getenv("REMEMBER_ME_EXPIRE_DAYS", "30"))

    DATABASE_URL: str = _database_url()
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", RENDER_EXTERNAL_URL or "http://localhost:5173").rstrip("/")

    # AI (Google Gemini)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()

    # Google OAuth
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    GOOGLE_CLIENT_SECRET: str = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    GOOGLE_REDIRECT_URI: str = os.getenv(
        "GOOGLE_REDIRECT_URI",
        f"{RENDER_EXTERNAL_URL or 'http://localhost:8000'}/api/auth/google/callback",
    ).strip()

    # Occupational APIs
    ONET_USERNAME: str = os.getenv("ONET_USERNAME", "").strip()
    ONET_PASSWORD: str = os.getenv("ONET_PASSWORD", "").strip()

    # Learning Resources APIs
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "").strip()

    @property
    def ai_configured(self) -> bool:
        return bool(self.GEMINI_API_KEY)

    @property
    def google_oauth_configured(self) -> bool:
        return bool(self.GOOGLE_CLIENT_ID and self.GOOGLE_CLIENT_SECRET)


@lru_cache()
def get_settings() -> Settings:
    return Settings()

"""Application configuration loaded from environment variables."""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application
    app_name: str = "LeadOrbit AI"
    app_version: str = "1.0.0"
    environment: str = "development"
    log_level: str = "INFO"
    demo_mode: bool = True

    # Security
    secret_key: str = "dev-secret-change-in-production"
    access_token_expire_minutes: int = 30
    algorithm: str = "HS256"

    # Database
    database_url: str = "postgresql+psycopg2://leadorbit:leadorbit@localhost:5432/leadorbit"

    # Reddit (PRAW, read-only)
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "LeadOrbitAI/1.0"
    reddit_subreddits: List[str] = ["gradadmissions", "MSCS", "studyAbroad", "Indian_Academia"]

    # Google Gemini
    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"

    # Automation / n8n
    n8n_webhook_secret: str = "dev-webhook-secret"
    n8n_base_url: str = "http://localhost:5678"
    slack_webhook_url: str = ""
    google_sheets_id: str = ""
    google_service_account_json: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

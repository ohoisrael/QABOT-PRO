"""Application configuration loaded from environment variables."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All app settings. Reads from .env file."""

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    google_api_key: str = ""
    app_name: str = "QABot Pro"
    log_level: str = "INFO"

    # Gemini model — 2.5-flash is the current free, stable model (Feb 2026+)
    gemini_model: str = "gemini-2.5-flash"
    gemini_temperature: float = 0.3  # Low temp = consistent QA output

    # Rate limits — protect free Gemini quota when deployed publicly
    rate_limit_generate: str = "5/minute"  # AI-heavy endpoint
    rate_limit_analyze: str = "5/minute"   # AI-heavy endpoint
    rate_limit_run: str = "10/minute"      # No AI, but hits external APIs


settings = Settings()

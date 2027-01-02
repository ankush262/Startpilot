from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env", str(_ROOT_ENV)),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_debug: bool = True
    secret_key: str = "change-me"
    frontend_url: str = "http://localhost:5173"
    agent_runs_db_path: Path = Path(__file__).resolve().parents[2] / "agent_runs.sqlite3"
    default_jurisdiction: str = "Global"
    http_timeout_seconds: float = 12.0
    user_agent: str = "Startpilot/0.1 (https://github.com/startpilot; dev@startpilot.local)"

    # Optional LLM provider keys (for synthesis & validation reasoning)
    default_ai_provider: str | None = None
    openrouter_api_key: str | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "openai/gpt-4o-mini"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash-lite"
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-3-5-sonnet-latest"

    # Optional external intelligence provider keys
    tavily_api_key: str | None = None
    serper_api_key: str | None = None
    brave_search_api_key: str | None = None  # BRAVE_SEARCH_API_KEY
    google_search_api_key: str | None = None  # GOOGLE_SEARCH_API_KEY (Programmable Search)
    google_search_cx: str | None = None  # GOOGLE_SEARCH_CX (search engine id)
    news_api_key: str | None = None
    ieee_api_key: str | None = None
    serpapi_key: str | None = None
    product_hunt_token: str | None = None
    linkedin_access_token: str | None = None
    linkedin_person_urn: str | None = None  # urn:li:person:XXXX (official OAuth)
    facebook_access_token: str | None = None
    x_bearer_token: str | None = None
    youtube_api_key: str | None = None
    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()

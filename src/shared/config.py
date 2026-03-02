"""Environment-based configuration using Pydantic BaseSettings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Platform configuration loaded from environment variables."""

    google_api_key: str
    tavily_api_key: str

    # Temporal
    temporal_address: str = "localhost:7233"
    temporal_namespace: str = "default"
    temporal_task_queue: str = "agent-orchestration-queue"

    # API
    api_port: int = 8000
    api_host: str = "0.0.0.0"

    # Environment
    env: str = "development"
    log_level: str = "debug"
    rate_limit_per_minute: int = 30

    # LangSmith (optional)
    langchain_tracing_v2: bool = False
    langchain_api_key: str = ""
    langchain_project: str = "ai-agent-platform"
    langchain_endpoint: str = "https://api.smith.langchain.com"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


def get_settings() -> Settings:
    """Create and validate settings from environment."""
    return Settings()

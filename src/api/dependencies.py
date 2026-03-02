"""FastAPI dependency injection."""

from functools import lru_cache

from temporalio.client import Client

from src.shared.config import Settings, get_settings

_temporal_client: Client | None = None


@lru_cache
def get_config() -> Settings:
    return get_settings()


async def get_temporal_client() -> Client:
    """Get or create Temporal client."""
    global _temporal_client
    if _temporal_client is None:
        settings = get_config()
        _temporal_client = await Client.connect(settings.temporal_address)
    return _temporal_client

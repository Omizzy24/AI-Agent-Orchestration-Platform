"""FastAPI application factory."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware.error_handler import platform_error_handler
from src.api.middleware.rate_limiter import RateLimiterMiddleware
from src.api.routes.agent import router as agent_router
from src.shared.config import get_settings
from src.shared.errors import PlatformError
from src.shared.logging import get_logger, setup_logging

logger = get_logger("app")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    setup_logging(settings.log_level)

    app = FastAPI(
        title="AI Agent Orchestration Platform",
        version="0.1.0",
        description="LangGraph + Temporal.io AI Agent Platform",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Rate limiter
    app.add_middleware(
        RateLimiterMiddleware,
        limit=settings.rate_limit_per_minute,
        window=60,
    )

    # Error handlers
    app.add_exception_handler(PlatformError, platform_error_handler)

    # Routes
    app.include_router(agent_router)

    @app.get("/health")
    async def health():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "service": "ai-agent-platform",
            "version": "0.1.0",
        }

    logger.info("app_created", env=settings.env)
    return app


def _get_app() -> FastAPI:
    """Lazy app creation for uvicorn."""
    return create_app()

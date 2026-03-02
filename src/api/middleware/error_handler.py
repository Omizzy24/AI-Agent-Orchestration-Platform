"""Global error handling middleware."""

from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError

from src.shared.errors import PlatformError, RateLimitError, TemporalConnectionError
from src.shared.logging import get_logger

logger = get_logger("error_handler")


async def platform_error_handler(request: Request, exc: PlatformError) -> JSONResponse:
    """Handle platform-specific errors."""
    status_map = {
        "VALIDATION_ERROR": 422,
        "RATE_LIMIT_EXCEEDED": 429,
        "SERVICE_UNAVAILABLE": 503,
        "TOOL_EXECUTION_FAILED": 502,
        "LLM_ERROR": 502,
        "INTERNAL_ERROR": 500,
    }
    status = status_map.get(exc.error_code, 500)

    headers = {}
    if isinstance(exc, RateLimitError):
        headers["Retry-After"] = str(exc.retry_after)

    logger.error("platform_error", error_code=exc.error_code, message=exc.message)

    return JSONResponse(
        status_code=status,
        content={
            "request_id": "",
            "success": False,
            "message": exc.message,
            "error_code": exc.error_code,
        },
        headers=headers,
    )

"""Custom exception hierarchy for the platform."""


class PlatformError(Exception):
    """Base exception for all platform errors."""

    def __init__(self, message: str, error_code: str = "INTERNAL_ERROR"):
        self.message = message
        self.error_code = error_code
        super().__init__(message)


class ValidationError(PlatformError):
    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")


class ToolExecutionError(PlatformError):
    def __init__(self, message: str):
        super().__init__(message, "TOOL_EXECUTION_FAILED")


class LLMError(PlatformError):
    def __init__(self, message: str):
        super().__init__(message, "LLM_ERROR")


class RateLimitError(PlatformError):
    def __init__(self, message: str, retry_after: int = 60):
        self.retry_after = retry_after
        super().__init__(message, "RATE_LIMIT_EXCEEDED")


class TemporalConnectionError(PlatformError):
    def __init__(self, message: str):
        super().__init__(message, "SERVICE_UNAVAILABLE")

"""Input validation and sanitization node."""

import re

from src.agent.state import AgentState
from src.shared.logging import get_logger
from src.shared.models import ValidationResult

logger = get_logger("input_validator")

# Patterns to strip from input
INJECTION_PATTERNS = [
    re.compile(r"<script[^>]*>.*?</script>", re.IGNORECASE | re.DOTALL),
    re.compile(r"<[^>]+>", re.IGNORECASE),
    re.compile(
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|ALTER)\b.*\b(FROM|INTO|TABLE|SET|WHERE)\b)",
        re.IGNORECASE,
    ),
    re.compile(r"['\";]--"),
    re.compile(r"(\{\{.*?\}\})", re.DOTALL),
]

MAX_INPUT_LENGTH = 5000


def input_validator_node(state: AgentState) -> dict:
    """Validate and sanitize user input."""
    try:
        message = state["message"]
        errors: list[str] = []

        if not message or not message.strip():
            return {
                "validation_result": ValidationResult(
                    is_valid=False,
                    errors=["Message cannot be empty"],
                    sanitized_input="",
                ),
                "nodes_executed": state.get("nodes_executed", [])
                + ["input_validator"],
            }

        if len(message) > MAX_INPUT_LENGTH:
            errors.append(f"Message exceeds maximum length of {MAX_INPUT_LENGTH}")

        # Sanitize
        sanitized = message.strip()
        for pattern in INJECTION_PATTERNS:
            sanitized = pattern.sub("", sanitized)
        sanitized = sanitized.strip()

        if not sanitized:
            errors.append("Message is empty after sanitization")

        is_valid = len(errors) == 0

        logger.info(
            "input_validated",
            is_valid=is_valid,
            original_length=len(message),
            sanitized_length=len(sanitized),
        )

        return {
            "validation_result": ValidationResult(
                is_valid=is_valid,
                errors=errors,
                sanitized_input=sanitized if is_valid else "",
            ),
            "nodes_executed": state.get("nodes_executed", []) + ["input_validator"],
        }
    except Exception as e:
        logger.error("input_validation_failed", error=str(e))
        return {
            "validation_result": ValidationResult(
                is_valid=False,
                errors=[f"Validation error: {str(e)}"],
                sanitized_input="",
            ),
            "nodes_executed": state.get("nodes_executed", []) + ["input_validator"],
            "error": str(e),
        }

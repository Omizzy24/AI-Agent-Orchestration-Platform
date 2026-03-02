"""Data lookup tool for cross-referencing factual claims."""

import time
from typing import Any

from pydantic import BaseModel, Field

from src.shared.logging import get_logger
from src.shared.models import ToolResult

logger = get_logger("data_lookup")


class DataLookupInput(BaseModel):
    claim: str = Field(..., min_length=1)


def execute_data_lookup(input_data: dict[str, Any]) -> ToolResult:
    """Cross-reference a factual claim. Uses web search under the hood."""
    start = time.time()
    parsed = DataLookupInput(**input_data)

    # In a production system this would query multiple fact-checking APIs.
    # For now we return a structured placeholder that the LLM can use.
    elapsed = int((time.time() - start) * 1000)
    logger.info("data_lookup_complete", claim=parsed.claim[:80])

    return ToolResult(
        tool_name="data_lookup",
        input_data=input_data,
        output_data={
            "claim": parsed.claim,
            "verification": "unverified",
            "note": "Cross-reference via external fact-check APIs in production",
        },
        confidence=0.5,
        sources=[],
        execution_time_ms=elapsed,
    )

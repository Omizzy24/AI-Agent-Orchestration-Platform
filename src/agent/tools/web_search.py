"""Web search tool using Tavily API."""

import time
from typing import Any

from pydantic import BaseModel, Field
from tavily import TavilyClient

from src.shared.config import get_settings
from src.shared.logging import get_logger
from src.shared.models import ToolResult

logger = get_logger("web_search")


class WebSearchInput(BaseModel):
    query: str = Field(..., min_length=1)
    max_results: int = Field(default=5, ge=1, le=10)


def execute_web_search(input_data: dict[str, Any]) -> ToolResult:
    """Execute a web search via Tavily."""
    start = time.time()
    parsed = WebSearchInput(**input_data)

    client = TavilyClient(api_key=get_settings().tavily_api_key)
    results = client.search(query=parsed.query, max_results=parsed.max_results)

    sources = [r.get("url", "") for r in results.get("results", [])]
    snippets = [
        {"title": r.get("title", ""), "url": r.get("url", ""), "content": r.get("content", "")}
        for r in results.get("results", [])
    ]

    elapsed = int((time.time() - start) * 1000)
    logger.info("web_search_complete", query=parsed.query, num_results=len(snippets))

    return ToolResult(
        tool_name="web_search",
        input_data=input_data,
        output_data={"results": snippets},
        confidence=0.8,
        sources=sources,
        execution_time_ms=elapsed,
    )

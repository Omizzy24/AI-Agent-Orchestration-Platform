"""Register built-in tools with the global registry."""

from src.agent.tools.analysis import AnalysisInput, execute_analysis
from src.agent.tools.data_lookup import DataLookupInput, execute_data_lookup
from src.agent.tools.registry import ToolDefinition, get_registry
from src.agent.tools.web_search import WebSearchInput, execute_web_search


def register_builtin_tools() -> None:
    """Register all built-in tools."""
    registry = get_registry()

    registry.register(ToolDefinition(
        name="web_search",
        description="Search the web for current information using Tavily",
        input_schema=WebSearchInput,
        execute_fn=execute_web_search,
    ))

    registry.register(ToolDefinition(
        name="data_lookup",
        description="Cross-reference factual claims against multiple sources",
        input_schema=DataLookupInput,
        execute_fn=execute_data_lookup,
    ))

    registry.register(ToolDefinition(
        name="analysis",
        description="Perform calculations, comparisons, and trend analysis",
        input_schema=AnalysisInput,
        execute_fn=execute_analysis,
    ))

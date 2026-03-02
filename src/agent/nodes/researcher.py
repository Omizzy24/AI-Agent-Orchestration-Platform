"""Researcher node — determines tools needed and invokes them."""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from src.agent.state import AgentState
from src.agent.tools.registry import get_registry
from src.shared.config import get_settings
from src.shared.logging import get_logger
from src.shared.models import QueryType, ToolResult

logger = get_logger("researcher")

TOOL_SELECTION_PROMPT = """Given the user query and its classification, decide which tools to use.
Available tools: {tools}

Query type: {query_type}
Query: {query}

Reply with a comma-separated list of tool names to invoke (e.g. "web_search" or "web_search,analysis").
If no tools are needed, reply "none"."""


def researcher_node(state: AgentState) -> dict:
    """Select and invoke tools, aggregate results."""
    try:
        query = state["validation_result"].sanitized_input
        query_type = state["query_type"]
        registry = get_registry()
        tool_names = [t.name for t in registry.list_tools()]

        # Use LLM to decide which tools
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=get_settings().google_api_key,
            temperature=0.0,
        )

        response = llm.invoke([
            SystemMessage(content="You select tools. Reply only with tool names."),
            HumanMessage(content=TOOL_SELECTION_PROMPT.format(
                tools=", ".join(tool_names),
                query_type=query_type.value if query_type else "research",
                query=query,
            )),
        ])

        raw = response.content.strip().lower()
        selected = [t.strip() for t in raw.split(",") if t.strip() in tool_names]

        # Default: at least web_search for non-conversational
        if not selected and query_type != QueryType.CONVERSATIONAL:
            selected = ["web_search"]

        # Execute tools and collect results
        results: list[ToolResult] = []
        failed_tools: list[str] = []

        for tool_name in selected:
            try:
                tool_def = registry.get(tool_name)
                # Build input based on tool type
                if tool_name == "web_search":
                    tool_input = {"query": query, "max_results": 5}
                elif tool_name == "data_lookup":
                    tool_input = {"claim": query}
                else:
                    tool_input = {"analysis_type": "general", "data_points": []}

                result = tool_def.execute_fn(tool_input)
                results.append(result)
                logger.info("tool_executed", tool=tool_name, time_ms=result.execution_time_ms)
            except Exception as e:
                logger.error("tool_failed", tool=tool_name, error=str(e))
                failed_tools.append(tool_name)

        logger.info(
            "research_complete",
            tools_selected=selected,
            tools_succeeded=len(results),
            tools_failed=len(failed_tools),
        )

        return {
            "tool_results": results,
            "nodes_executed": state.get("nodes_executed", []) + ["researcher"],
        }
    except Exception as e:
        logger.error("researcher_failed", error=str(e))
        return {
            "tool_results": [],
            "nodes_executed": state.get("nodes_executed", []) + ["researcher"],
            "error": str(e),
        }

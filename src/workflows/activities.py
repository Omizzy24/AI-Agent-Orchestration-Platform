"""Temporal activities wrapping LangGraph and tool execution."""

import time
import uuid

from temporalio import activity

from src.agent.graph import build_agent_graph
from src.agent.tools.registry import get_registry
from src.shared.logging import bind_correlation_id, get_logger
from src.shared.models import AgentSettings, ToolResult, WorkflowInput, WorkflowOutput

logger = get_logger("activities")


@activity.defn
async def execute_agent_graph(input: WorkflowInput) -> WorkflowOutput:
    """Run the full LangGraph agent as a Temporal activity."""
    bind_correlation_id(input.correlation_id)
    start = time.time()

    logger.info("agent_activity_start", request_id=input.request_id)

    graph = build_agent_graph()

    initial_state = {
        "message": input.message,
        "user_id": input.user_id,
        "correlation_id": input.correlation_id,
        "settings": input.settings,
        "validation_result": None,
        "query_type": None,
        "tool_results": [],
        "llm_response": None,
        "guardrail_result": None,
        "final_response": None,
        "nodes_executed": [],
        "error": None,
    }

    result = await graph.ainvoke(initial_state)
    elapsed = int((time.time() - start) * 1000)

    response = result["final_response"]
    response.execution_time_ms = elapsed
    response.workflow_id = input.request_id

    logger.info("agent_activity_complete", request_id=input.request_id, elapsed_ms=elapsed)

    return WorkflowOutput(
        request_id=input.request_id,
        success=response.success,
        response=response,
        execution_time_ms=elapsed,
    )


@activity.defn
async def execute_tool(tool_name: str, input_data: dict, correlation_id: str) -> ToolResult:
    """Execute a single tool as a Temporal activity."""
    bind_correlation_id(correlation_id)
    logger.info("tool_activity_start", tool=tool_name)

    registry = get_registry()
    tool_def = registry.get(tool_name)
    result = tool_def.execute_fn(input_data)

    logger.info("tool_activity_complete", tool=tool_name, time_ms=result.execution_time_ms)
    return result

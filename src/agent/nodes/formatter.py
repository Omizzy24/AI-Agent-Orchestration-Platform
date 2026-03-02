"""Formatter node — assembles the final response with metadata."""

from datetime import datetime, timezone

from src.agent.state import AgentState
from src.shared.logging import get_logger
from src.shared.models import (
    AgentExecutionResponse,
    ExecutionMetadata,
    QueryType,
    ResponseData,
)

logger = get_logger("formatter")


def formatter_node(state: AgentState) -> dict:
    """Assemble the final AgentExecutionResponse."""
    try:
        error = state.get("error")
        correlation_id = state.get("correlation_id", "")
        nodes = state.get("nodes_executed", []) + ["formatter"]

        # Error path
        if error:
            resp = AgentExecutionResponse(
                request_id=correlation_id,
                success=False,
                message=f"Processing error: {error}",
                workflow_id="",
                execution_time_ms=0,
            )
            return {"final_response": resp, "nodes_executed": nodes}

        # Validation failure path
        validation = state.get("validation_result")
        if validation and not validation.is_valid:
            resp = AgentExecutionResponse(
                request_id=correlation_id,
                success=False,
                message="Validation failed: " + "; ".join(validation.errors),
                workflow_id="",
                execution_time_ms=0,
            )
            return {"final_response": resp, "nodes_executed": nodes}

        # Success path
        guardrail = state.get("guardrail_result")
        tool_results = state.get("tool_results", [])
        query_type = state.get("query_type", QueryType.CONVERSATIONAL)

        content = guardrail.filtered_content if guardrail else state.get("llm_response", "")
        guardrail_status = "passed" if (guardrail and guardrail.passed) else "skipped"
        if guardrail and not guardrail.passed:
            guardrail_status = "failed"
            content = "Response blocked by safety guardrails."

        # Aggregate confidence and sources from tool results
        sources = []
        confidences = []
        tools_invoked = []
        for tr in tool_results:
            sources.extend(tr.sources)
            confidences.append(tr.confidence)
            tools_invoked.append(tr.tool_name)

        avg_confidence = sum(confidences) / len(confidences) if confidences else None

        data = ResponseData(
            original_input=state.get("message", ""),
            processed_content=content,
            validation_status="valid",
            guardrail_status=guardrail_status,
            model="gemini-2.0-flash",
            tokens_used=0,
            query_type=query_type,
        )

        metadata = ExecutionMetadata(
            processing_time_ms=0,
            nodes_executed=nodes,
            tools_invoked=tools_invoked,
            correlation_id=correlation_id,
            timestamp=datetime.now(timezone.utc),
            confidence=avg_confidence,
            sources=list(set(sources)),
        )

        resp = AgentExecutionResponse(
            request_id=correlation_id,
            success=True,
            message="Query processed successfully",
            data=data,
            metadata=metadata,
            workflow_id="",
            execution_time_ms=0,
        )

        logger.info("response_formatted", success=True)
        return {"final_response": resp, "nodes_executed": nodes}

    except Exception as e:
        logger.error("formatter_failed", error=str(e))
        resp = AgentExecutionResponse(
            request_id=state.get("correlation_id", ""),
            success=False,
            message=f"Formatting error: {str(e)}",
            workflow_id="",
            execution_time_ms=0,
        )
        return {"final_response": resp, "nodes_executed": state.get("nodes_executed", []) + ["formatter"]}

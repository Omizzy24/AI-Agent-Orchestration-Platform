"""Agent state definition for LangGraph."""

from typing import Optional, TypedDict

from src.shared.models import (
    AgentExecutionResponse,
    AgentSettings,
    GuardrailResult,
    QueryType,
    ToolResult,
    ValidationResult,
)


class AgentState(TypedDict):
    message: str
    user_id: str
    correlation_id: str
    settings: AgentSettings
    validation_result: Optional[ValidationResult]
    query_type: Optional[QueryType]
    tool_results: list[ToolResult]
    llm_response: Optional[str]
    guardrail_result: Optional[GuardrailResult]
    final_response: Optional[AgentExecutionResponse]
    nodes_executed: list[str]
    error: Optional[str]

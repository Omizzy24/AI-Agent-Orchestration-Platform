"""Conditional edge functions for the LangGraph agent."""

from src.agent.state import AgentState
from src.shared.models import QueryType


def route_after_validation(state: AgentState) -> str:
    """Route based on validation result."""
    validation = state.get("validation_result")
    if validation and not validation.is_valid:
        return "formatter"
    return "router"


def route_by_query_type(state: AgentState) -> str:
    """Route based on query classification."""
    query_type = state.get("query_type")
    if query_type == QueryType.CONVERSATIONAL:
        return "synthesizer"
    return "researcher"


def route_after_guardrail(state: AgentState) -> str:
    """Route based on guardrail result."""
    guardrail = state.get("guardrail_result")
    if guardrail and not guardrail.passed:
        return "formatter"
    return "formatter"


def should_run_guardrails(state: AgentState) -> str:
    """Decide whether to run guardrails or skip to formatter."""
    settings = state.get("settings")
    if settings and not settings.enable_guardrails:
        return "formatter"
    return "guardrail"

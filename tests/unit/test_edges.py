"""Unit tests for conditional edge routing logic."""

from src.agent.edges.routing import (
    route_after_validation,
    route_by_query_type,
    should_run_guardrails,
)
from src.shared.models import AgentSettings, QueryType, ValidationResult


def _state(query_type=None, is_valid=True, enable_guardrails=True):
    return {
        "message": "test",
        "user_id": "u1",
        "correlation_id": "c1",
        "settings": AgentSettings(enable_guardrails=enable_guardrails),
        "validation_result": ValidationResult(
            is_valid=is_valid, errors=[] if is_valid else ["err"], sanitized_input="test"
        ),
        "query_type": query_type,
        "tool_results": [],
        "llm_response": None,
        "guardrail_result": None,
        "final_response": None,
        "nodes_executed": [],
        "error": None,
    }


class TestRouteAfterValidation:
    def test_valid_goes_to_router(self):
        assert route_after_validation(_state(is_valid=True)) == "router"

    def test_invalid_goes_to_formatter(self):
        assert route_after_validation(_state(is_valid=False)) == "formatter"


class TestRouteByQueryType:
    def test_conversational_skips_researcher(self):
        assert route_by_query_type(_state(QueryType.CONVERSATIONAL)) == "synthesizer"

    def test_factual_goes_to_researcher(self):
        assert route_by_query_type(_state(QueryType.FACTUAL)) == "researcher"

    def test_research_goes_to_researcher(self):
        assert route_by_query_type(_state(QueryType.RESEARCH)) == "researcher"

    def test_analytical_goes_to_researcher(self):
        assert route_by_query_type(_state(QueryType.ANALYTICAL)) == "researcher"


class TestShouldRunGuardrails:
    def test_enabled_goes_to_guardrail(self):
        assert should_run_guardrails(_state(enable_guardrails=True)) == "guardrail"

    def test_disabled_goes_to_formatter(self):
        assert should_run_guardrails(_state(enable_guardrails=False)) == "formatter"

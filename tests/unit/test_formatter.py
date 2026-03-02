"""Unit tests for formatter node."""

from src.agent.nodes.formatter import formatter_node
from src.shared.models import (
    AgentSettings,
    GuardrailResult,
    QueryType,
    ToolResult,
    ValidationResult,
)


class TestFormatterNode:
    def _make_state(self, **overrides):
        base = {
            "message": "test query",
            "user_id": "u1",
            "correlation_id": "corr-123",
            "settings": AgentSettings(),
            "validation_result": ValidationResult(
                is_valid=True, errors=[], sanitized_input="test query"
            ),
            "query_type": QueryType.CONVERSATIONAL,
            "tool_results": [],
            "llm_response": "Paris is the capital.",
            "guardrail_result": GuardrailResult(
                passed=True, filtered_content="Paris is the capital."
            ),
            "final_response": None,
            "nodes_executed": ["input_validator", "router", "synthesizer", "guardrail"],
            "error": None,
        }
        base.update(overrides)
        return base

    def test_success_response(self):
        result = formatter_node(self._make_state())
        resp = result["final_response"]
        assert resp.success is True
        assert resp.data is not None
        assert resp.metadata is not None
        assert resp.request_id == "corr-123"

    def test_error_response(self):
        result = formatter_node(self._make_state(error="Something broke"))
        resp = result["final_response"]
        assert resp.success is False
        assert "Something broke" in resp.message

    def test_validation_failure_response(self):
        state = self._make_state(
            validation_result=ValidationResult(
                is_valid=False, errors=["Bad input"], sanitized_input=""
            )
        )
        result = formatter_node(state)
        assert result["final_response"].success is False

    def test_tool_results_in_metadata(self):
        tr = ToolResult(
            tool_name="web_search",
            input_data={"q": "test"},
            output_data={"r": "ok"},
            confidence=0.9,
            sources=["http://a.com"],
            execution_time_ms=50,
        )
        result = formatter_node(self._make_state(tool_results=[tr]))
        meta = result["final_response"].metadata
        assert "web_search" in meta.tools_invoked
        assert meta.confidence == 0.9
        assert "http://a.com" in meta.sources

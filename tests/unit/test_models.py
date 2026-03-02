"""Unit tests for Pydantic data models."""

import pytest
from pydantic import ValidationError

from src.shared.models import (
    AgentExecutionRequest,
    AgentExecutionResponse,
    AgentSettings,
    ErrorResponse,
    ExecutionMetadata,
    GuardrailResult,
    QueryType,
    ResponseData,
    ToolResult,
    ValidationResult,
    WorkflowInput,
    WorkflowOutput,
)


class TestAgentSettings:
    def test_defaults(self):
        s = AgentSettings()
        assert s.temperature == 0.7
        assert s.enable_guardrails is True
        assert s.max_tokens == 2048

    def test_custom_values(self):
        s = AgentSettings(temperature=1.0, enable_guardrails=False, max_tokens=4096)
        assert s.temperature == 1.0
        assert s.enable_guardrails is False

    def test_temperature_out_of_range(self):
        with pytest.raises(ValidationError):
            AgentSettings(temperature=3.0)

    def test_max_tokens_out_of_range(self):
        with pytest.raises(ValidationError):
            AgentSettings(max_tokens=0)
        with pytest.raises(ValidationError):
            AgentSettings(max_tokens=10000)


class TestAgentExecutionRequest:
    def test_valid_request(self):
        r = AgentExecutionRequest(message="Hello", user_id="u1")
        assert r.message == "Hello"
        assert r.settings is None

    def test_empty_message_rejected(self):
        with pytest.raises(ValidationError):
            AgentExecutionRequest(message="", user_id="u1")

    def test_missing_user_id_rejected(self):
        with pytest.raises(ValidationError):
            AgentExecutionRequest(message="Hello", user_id="")

    def test_unknown_fields_ignored(self):
        r = AgentExecutionRequest(message="Hi", user_id="u1", foo="bar")
        assert not hasattr(r, "foo")


class TestToolResult:
    def test_valid(self):
        tr = ToolResult(
            tool_name="web_search",
            input_data={"q": "test"},
            output_data={"r": "ok"},
            confidence=0.9,
            sources=["http://example.com"],
            execution_time_ms=100,
        )
        assert tr.confidence == 0.9

    def test_confidence_out_of_range(self):
        with pytest.raises(ValidationError):
            ToolResult(
                tool_name="t", input_data={}, output_data={},
                confidence=1.5, execution_time_ms=0,
            )

    def test_negative_execution_time(self):
        with pytest.raises(ValidationError):
            ToolResult(
                tool_name="t", input_data={}, output_data={},
                confidence=0.5, execution_time_ms=-1,
            )


class TestSerializationRoundTrip:
    def test_agent_settings_roundtrip(self):
        original = AgentSettings(temperature=1.2, max_tokens=1024)
        restored = AgentSettings.model_validate_json(original.model_dump_json())
        assert original == restored

    def test_tool_result_roundtrip(self):
        original = ToolResult(
            tool_name="web_search", input_data={"q": "test"},
            output_data={"r": "ok"}, confidence=0.8,
            sources=["http://a.com"], execution_time_ms=50,
        )
        restored = ToolResult.model_validate_json(original.model_dump_json())
        assert original == restored

    def test_error_response_roundtrip(self):
        original = ErrorResponse(request_id="r1", message="fail", error_code="LLM_ERROR")
        restored = ErrorResponse.model_validate_json(original.model_dump_json())
        assert original == restored

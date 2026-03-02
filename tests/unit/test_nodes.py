"""Unit tests for LangGraph nodes."""

import pytest
from unittest.mock import patch, MagicMock

from src.agent.nodes.input_validator import input_validator_node
from src.shared.models import AgentSettings, QueryType, ValidationResult


class TestInputValidator:
    def test_valid_input(self, sample_agent_state):
        result = input_validator_node(sample_agent_state)
        vr = result["validation_result"]
        assert vr.is_valid is True
        assert vr.sanitized_input == "What is the capital of France?"

    def test_empty_input(self, sample_agent_state):
        sample_agent_state["message"] = ""
        result = input_validator_node(sample_agent_state)
        assert result["validation_result"].is_valid is False

    def test_whitespace_only(self, sample_agent_state):
        sample_agent_state["message"] = "   "
        result = input_validator_node(sample_agent_state)
        assert result["validation_result"].is_valid is False

    def test_script_injection_removed(self, sample_agent_state):
        sample_agent_state["message"] = "Hello <script>alert('xss')</script> world"
        result = input_validator_node(sample_agent_state)
        vr = result["validation_result"]
        assert "<script>" not in vr.sanitized_input
        assert vr.is_valid is True

    def test_sql_injection_removed(self, sample_agent_state):
        sample_agent_state["message"] = "test'; DROP TABLE users;--"
        result = input_validator_node(sample_agent_state)
        vr = result["validation_result"]
        assert "DROP TABLE" not in vr.sanitized_input

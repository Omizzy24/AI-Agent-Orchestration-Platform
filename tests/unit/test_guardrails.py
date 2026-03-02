"""Unit tests for guardrail node."""

import pytest

from src.agent.nodes.guardrail import guardrail_node
from src.shared.models import AgentSettings


class TestGuardrailNode:
    def _make_state(self, llm_response, enable_guardrails=True):
        return {
            "message": "test",
            "user_id": "u1",
            "correlation_id": "c1",
            "settings": AgentSettings(enable_guardrails=enable_guardrails),
            "validation_result": None,
            "query_type": None,
            "tool_results": [],
            "llm_response": llm_response,
            "guardrail_result": None,
            "final_response": None,
            "nodes_executed": [],
            "error": None,
        }

    def test_clean_content_passes(self):
        state = self._make_state("The capital of France is Paris.")
        result = guardrail_node(state)
        gr = result["guardrail_result"]
        assert gr.passed is True
        assert gr.pii_detected is False

    def test_email_detected(self):
        state = self._make_state("Contact us at user@example.com for info.")
        result = guardrail_node(state)
        gr = result["guardrail_result"]
        assert gr.pii_detected is True
        assert "REDACTED_EMAIL" in gr.filtered_content

    def test_ssn_detected(self):
        state = self._make_state("SSN is 123-45-6789.")
        result = guardrail_node(state)
        assert result["guardrail_result"].pii_detected is True

    def test_phone_detected(self):
        state = self._make_state("Call (555) 123-4567.")
        result = guardrail_node(state)
        assert result["guardrail_result"].pii_detected is True

    def test_financial_disclaimer(self):
        state = self._make_state("You should invest in stocks for your portfolio.")
        result = guardrail_node(state)
        gr = result["guardrail_result"]
        assert "financial" in " ".join(gr.flags)
        assert "Disclaimer" in gr.filtered_content

    def test_medical_disclaimer(self):
        state = self._make_state("This medication treats symptoms effectively.")
        result = guardrail_node(state)
        assert "Disclaimer" in result["guardrail_result"].filtered_content

    def test_legal_disclaimer(self):
        state = self._make_state("You should file a lawsuit against them.")
        result = guardrail_node(state)
        assert "Disclaimer" in result["guardrail_result"].filtered_content

    def test_guardrails_skipped_when_disabled(self):
        state = self._make_state("SSN 123-45-6789", enable_guardrails=False)
        result = guardrail_node(state)
        gr = result["guardrail_result"]
        assert gr.passed is True
        # Content passes through unfiltered
        assert "123-45-6789" in gr.filtered_content
